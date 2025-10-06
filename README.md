# CDR Processing System

Real-time Call Detail Record processing with live progress tracking and data visualization.

## Quick Start

**Prerequisites**: Docker Desktop

```bash
git clone https://github.com/vadirajh/cdr-processor.git 
cd cdr-processor
docker-compose up --build
```

**Access**:
- UI: http://localhost:3000
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Features

- Real-time upload progress via WebSockets
- Three CDR parsing formats (Basic, Extended, Hex)
- Interactive dashboard with charts
- Modern React + TypeScript UI
- FastAPI backend with async support
- Docker containerized
- 77%+ test coverage

## CDR Formats

### Basic Format
**Detection**: Record ID ends in 0,1,2,3,5,7,8,9

**Format**: `<id>,<bytes_used>`

**Example**: `123,5000`

### Extended Format
**Detection**: Record ID ends in 4

**Format**: `<id>,<dmcc>,<mnc>,<bytes_used>,<cellid>`

**Example**: `1234,a03,9523,1024,193955`

### Hex Format
**Detection**: Record ID ends in 6

**Format**: `<id>,<24_character_hex_string>`

**Example**: `7296,00b600047aacc0a800000001`

**Hex Structure** (24 chars):
- Chars 0-3: MNC
- Chars 4-7: Bytes Used
- Chars 8-15: Cell ID
- Chars 16-23: IP Address

## Project Structure

```
cdr-processor/
├── backend/              # Python/FastAPI
│   ├── app/
│   │   ├── main.py      # API endpoints
│   │   ├── models.py    # Database models
│   │   ├── parsers/     # CDR parsing logic
│   │   └── websocket_manager.py
│   └── tests/           # Backend tests
├── frontend/            # React/TypeScript
│   ├── src/
│   │   ├── components/  # React components
│   │   ├── hooks/       # Custom hooks
│   │   └── services/    # API integration
│   └── tests/          # Frontend tests
├── test_data/          # Sample CDR files
└── docker-compose.yml
```

## API Endpoints

**Upload File**
```
POST /api/upload?client_id={optional}
```

**Get Records**
```
GET /api/records?skip=0&limit=100
```

**Dashboard Stats**
```
GET /api/dashboard/stats
```

**Delete All**
```
DELETE /api/records
```

**WebSocket**
```
WS /ws/{client_id}
```

Full docs: http://localhost:8000/docs

## Testing

### Backend Tests
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pytest tests/ -v
```

### Frontend Tests
```bash
cd frontend
npm install
npm test
```

### All Tests
```bash
./run_tests.sh
```

## Development

### Backend Local
```bash
cd backend
uvicorn app.main:app --reload
```

### Frontend Local
```bash
cd frontend
npm run dev
```

## Tech Stack

**Backend**
- Python 3.11
- FastAPI
- PostgreSQL
- SQLAlchemy
- WebSockets

**Frontend**
- React 18
- TypeScript
- Vite
- Tailwind CSS
- Recharts

**Infrastructure**
- Docker
- Docker Compose
- Nginx

## Performance

- 1,000 records: ~0.5s processing
- Real-time progress every 10 lines
- Batch DB inserts (1,000/batch)
- WebSocket updates for live UX

## Troubleshooting

### Ports Already in Use
Edit `docker-compose.yml` ports section.

### Database Issues
```bash
docker-compose down -v
docker-compose up --build
```

### View Logs
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Test Failures
```bash
# Backend
rm -rf .pytest_cache
pytest --cache-clear

# Frontend
npx vitest --clearCache
```

## Sample Data

Test files in `test_data/`:
- `valid_all_formats.txt` - Mixed formats
- `large_file.txt` - Performance testing
- `malformed.txt` - Error handling

## Documentation

- [TESTING.md](TESTING.md) - Testing guide
- [ARCHITECTURE.md](ARCHITECTURE.md) - System design
- [DEPLOYMENT.md](DEPLOYMENT.md) - Production deployment

## License

Created as technical assessment project.

## Author

Built with FastAPI, React, PostgreSQL, and Docker.

Last Updated: 2025-10-06
