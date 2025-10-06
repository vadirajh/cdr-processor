import pytest
from httpx import AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db
from app.models import UsageRecord

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.mark.asyncio
class TestRootEndpoint:
    async def test_root_returns_status(self):
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/")
        assert response.status_code == 200
        assert response.json()["status"] == "running"


@pytest.mark.asyncio
class TestUploadEndpoint:
    async def test_upload_valid_file(self):
        # Fixed: Changed 456 (ends in 6) to 457 (ends in 7 = basic)
        file_content = b"123,5000\n457,10000"
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/api/upload",
                files={"file": ("test.txt", file_content, "text/plain")}
            )
        
        assert response.status_code == 200
        data = response.json()
        assert data["records_processed"] == 2
        assert data["message"] == "File processed successfully"
    
    async def test_upload_mixed_formats(self):
        file_content = b"""123,5000
7296,00b600047aacc0a800000001
1234,a03,9523,1024,193955"""
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/api/upload",
                files={"file": ("test.txt", file_content, "text/plain")}
            )
        
        assert response.status_code == 200
        assert response.json()["records_processed"] == 3
    
    async def test_upload_empty_file(self):
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/api/upload",
                files={"file": ("test.txt", b"", "text/plain")}
            )
        
        assert response.status_code == 200
        assert response.json()["records_processed"] == 0


@pytest.mark.asyncio
class TestRecordsEndpoint:
    async def test_get_empty_records(self):
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/api/records")
        assert response.status_code == 200
        assert response.json() == []
    
    async def test_get_records_after_upload(self):
        # Fixed: Changed 456 to 457
        file_content = b"123,5000\n457,10000"
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            await client.post(
                "/api/upload",
                files={"file": ("test.txt", file_content, "text/plain")}
            )
            response = await client.get("/api/records")
        
        assert response.status_code == 200
        records = response.json()
        assert len(records) == 2
    
    async def test_pagination(self):
        file_content = b"\n".join([f"{i},1024".encode() for i in range(1, 51, 2)])  # Skip even numbers to avoid IDs ending in 4 or 6
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            await client.post(
                "/api/upload",
                files={"file": ("test.txt", file_content, "text/plain")}
            )
            response = await client.get("/api/records?skip=0&limit=10")
        
        assert response.status_code == 200
        assert len(response.json()) == 10


@pytest.mark.asyncio
class TestDashboardEndpoint:
    async def test_dashboard_stats_empty(self):
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/api/dashboard/stats")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_records"] == 0
        assert data["total_bytes"] == 0
    
    async def test_dashboard_stats_with_data(self):
        file_content = b"""123,5000
1234,a03,9523,1024,193955
7296,00b600047aacc0a800000001"""
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            await client.post(
                "/api/upload",
                files={"file": ("test.txt", file_content, "text/plain")}
            )
            response = await client.get("/api/dashboard/stats")
        
        data = response.json()
        assert data["total_records"] == 3
        assert data["scheme_distribution"]["basic"] == 1
        assert data["scheme_distribution"]["extended"] == 1
        assert data["scheme_distribution"]["hex"] == 1


@pytest.mark.asyncio
class TestDeleteEndpoint:
    async def test_delete_all_records(self):
        # Fixed: Changed 456 to 457
        file_content = b"123,5000\n457,10000"
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            await client.post(
                "/api/upload",
                files={"file": ("test.txt", file_content, "text/plain")}
            )
            response = await client.delete("/api/records")
        
        assert response.status_code == 200
        assert "Deleted 2 records" in response.json()["message"]
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/api/records")
        assert len(response.json()) == 0
