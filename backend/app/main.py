from fastapi import FastAPI, File, UploadFile, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
import app.models as models
import app.schemas as schemas
from app.database import engine, get_db
from app.parsers.cdr_parser import parse_cdr_file
from app.websocket_manager import manager
import asyncio

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="CDR Processing System")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "CDR Processing System API", "status": "running"}

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket, client_id)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, client_id)

@app.post("/api/upload", response_model=schemas.UploadResponse)
async def upload_cdr_file(
    file: UploadFile = File(...),
    client_id: str = None,
    db: Session = Depends(get_db)
):
    """Upload and process a CDR file with real-time progress"""
    
    content = await file.read()
    file_content = content.decode('utf-8')
    
    lines = file_content.strip().splitlines()
    total_lines = len(lines)
    
    if client_id:
        await manager.send_progress(client_id, {
            "status": "started",
            "total_lines": total_lines,
            "processed": 0,
            "progress": 0
        })
    
    parsed_records = []
    parsing_stats = {"basic": 0, "extended": 0, "hex": 0, "errors": 0}
    
    from app.parsers.cdr_parser import parse_cdr_line, determine_parsing_scheme
    
    for idx, line in enumerate(lines, 1):
        if not line.strip():
            continue
        
        try:
            record = parse_cdr_line(line)
            if record:
                parsed_records.append(record)
                scheme = determine_parsing_scheme(record["record_id"])
                parsing_stats[scheme] += 1
        except Exception as e:
            parsing_stats["errors"] += 1
            print(f"Error parsing line {idx}: {e}")
        
        if client_id and (idx % 10 == 0 or idx == total_lines):
            progress = (idx / total_lines) * 100
            await manager.send_progress(client_id, {
                "status": "processing",
                "total_lines": total_lines,
                "processed": idx,
                "progress": round(progress, 1),
                "stats": parsing_stats
            })
            await asyncio.sleep(0.01)
    
    if client_id:
        await manager.send_progress(client_id, {
            "status": "saving",
            "message": "Saving to database..."
        })
    
    # Save to database properly
    saved_records = []
    batch_size = 1000
    
    for i in range(0, len(parsed_records), batch_size):
        batch = parsed_records[i:i+batch_size]
        batch_records = []
        
        for record_data in batch:
            db_record = models.UsageRecord(**record_data)
            db.add(db_record)
            batch_records.append(db_record)
        
        db.flush()  # Flush to get IDs without committing
        saved_records.extend(batch_records)
        
        if client_id:
            saved = min(i + batch_size, len(parsed_records))
            await manager.send_progress(client_id, {
                "status": "saving",
                "saved": saved,
                "total": len(parsed_records)
            })
    
    db.commit()  # Commit everything at once
    
    # Refresh all records to ensure IDs are loaded
    for record in saved_records:
        db.refresh(record)
    
    if client_id:
        await manager.send_progress(client_id, {
            "status": "complete",
            "total_records": len(saved_records),
            "stats": parsing_stats
        })
    
    return {
        "message": "File processed successfully",
        "records_processed": len(saved_records),
        "records": saved_records[:100]
    }

@app.get("/api/records", response_model=List[schemas.UsageRecord])
def get_records(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all usage records with pagination"""
    records = db.query(models.UsageRecord).offset(skip).limit(limit).all()
    return records

@app.get("/api/records/{record_id}", response_model=schemas.UsageRecord)
def get_record(record_id: int, db: Session = Depends(get_db)):
    """Get a specific record by ID"""
    record = db.query(models.UsageRecord).filter(models.UsageRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    return record

@app.get("/api/dashboard/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get statistics for dashboard"""
    
    total_records = db.query(func.count(models.UsageRecord.id)).scalar()
    total_bytes = db.query(func.sum(models.UsageRecord.bytes_used)).scalar() or 0
    
    all_records = db.query(models.UsageRecord.record_id).all()
    scheme_counts = {"basic": 0, "extended": 0, "hex": 0}
    
    for record in all_records:
        last_digit = record.record_id % 10
        if last_digit == 4:
            scheme_counts["extended"] += 1
        elif last_digit == 6:
            scheme_counts["hex"] += 1
        else:
            scheme_counts["basic"] += 1
    
    top_usage = db.query(models.UsageRecord)\
        .order_by(models.UsageRecord.bytes_used.desc())\
        .limit(10)\
        .all()
    
    avg_bytes = db.query(func.avg(models.UsageRecord.bytes_used)).scalar() or 0
    unique_mncs = db.query(func.count(func.distinct(models.UsageRecord.mnc))).scalar()
    unique_cells = db.query(func.count(func.distinct(models.UsageRecord.cellid))).scalar()
    
    return {
        "total_records": total_records,
        "total_bytes": int(total_bytes),
        "average_bytes": int(avg_bytes),
        "scheme_distribution": scheme_counts,
        "unique_mncs": unique_mncs,
        "unique_cells": unique_cells,
        "top_usage": [
            {
                "id": r.id,
                "record_id": r.record_id,
                "bytes_used": r.bytes_used
            } for r in top_usage
        ]
    }

@app.delete("/api/records")
def delete_all_records(db: Session = Depends(get_db)):
    """Delete all records (useful for testing)"""
    count = db.query(models.UsageRecord).delete()
    db.commit()
    return {"message": f"Deleted {count} records"}
