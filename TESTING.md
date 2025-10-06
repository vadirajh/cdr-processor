# Testing Guide

Comprehensive testing documentation for the CDR Processing System.

## Quick Start

Run all tests:
```bash
./run_tests.sh
```

Or run individually:
```bash
# Backend tests
cd backend && pytest tests/ -v

# Frontend tests
cd frontend && npm test
```

## Backend Testing

### Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Running Tests

```bash
# All tests
pytest

# Specific file
pytest tests/test_parsers.py

# Specific test
pytest tests/test_parsers.py::TestParseBasic::test_valid_basic_line

# With verbose output
pytest -v

# With coverage
pytest --cov=app --cov-report=html

# Stop on first failure
pytest -x
```

### Test Structure

```
backend/tests/
├── conftest.py          # Test configuration
├── test_parsers.py      # Parser unit tests (25 tests)
└── test_api.py          # API endpoint tests (15 tests)
```

### Test Categories

**Parser Tests** (test_parsers.py):
- Scheme detection
- Basic format parsing
- Extended format parsing
- Hex format parsing
- Edge cases and errors

**API Tests** (test_api.py):
- Endpoint testing
- File upload validation
- Database operations
- Response formats

### Example Backend Test

```python
def test_parse_basic_line():
    # Arrange
    input_line = "123,5000"
    
    # Act
    result = parse_basic(input_line)
    
    # Assert
    assert result["record_id"] == 123
    assert result["bytes_used"] == 5000
    assert result["mnc"] is None
```

### Async Tests

```python
@pytest.mark.asyncio
async def test_upload_endpoint():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post(
            "/api/upload",
            files={"file": ("test.txt", b"123,5000", "text/plain")}
        )
    assert response.status_code == 200
```

## Frontend Testing

### Setup

```bash
cd frontend
npm install
```

### Running Tests

```bash
# All tests
npm test

# Interactive UI
npm run test:ui

# With coverage
npm run test:coverage

# Watch mode
npm test -- --watch

# Specific file
npm test -- src/components/FileUpload.test.tsx
```

### Test Structure

```
frontend/src/
├── components/
│   ├── FileUpload.test.tsx
│   ├── RecordsTable.test.tsx
│   └── Dashboard.test.tsx
├── lib/
│   └── utils.test.ts
└── test/
    └── setup.ts
```

### Example Frontend Test

```typescript
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

it('handles file upload', async () => {
  const user = userEvent.setup();
  render(<FileUpload onUploadSuccess={vi.fn()} />);
  
  const file = new File(['content'], 'test.txt');
  const input = screen.getByLabelText(/choose file/i);
  
  await user.upload(input, file);
  
  expect(screen.getByText('test.txt')).toBeInTheDocument();
});
```

### Utility Testing

```typescript
import { formatBytes } from './utils';

describe('formatBytes', () => {
  it('formats bytes correctly', () => {
    expect(formatBytes(1024)).toBe('1 KB');
    expect(formatBytes(1048576)).toBe('1 MB');
  });
});
```

## Test Coverage

### Current Coverage

**Backend**: 77% total
- `cdr_parser.py`: 76%
- `main.py`: 80%
- `models.py`: 100%
- `schemas.py`: 100%

**Frontend**: 80%+ total
- Components: 85%
- Utilities: 100%
- Hooks: 75%

### Viewing Reports

```bash
# Backend
cd backend
pytest --cov=app --cov-report=html
open htmlcov/index.html

# Frontend
cd frontend
npm run test:coverage
open coverage/index.html
```

## Test Data

Located in `test_data/`:
- `valid_all_formats.txt` - Mixed format records
- `only_basic.txt` - Basic format only
- `only_extended.txt` - Extended format only
- `only_hex.txt` - Hex format only
- `large_file.txt` - Performance testing (20 records)
- `malformed.txt` - Error handling

## Writing Tests

### Naming Conventions

```python
# Backend
def test_{what}_{condition}_{expected}():
    pass

# Example
def test_parse_basic_with_invalid_format_raises_error():
    pass
```

```typescript
// Frontend
describe('Component', () => {
  it('does something when condition', () => {});
});
```

### AAA Pattern

```python
def test_example():
    # Arrange - Setup
    input_data = "123,5000"
    
    # Act - Execute
    result = parse_basic(input_data)
    
    # Assert - Verify
    assert result["bytes_used"] == 5000
```

## Integration Testing

### Manual Tests

1. **Upload Flow**
   - Start: `docker-compose up`
   - Upload `valid_all_formats.txt`
   - Verify progress updates
   - Check dashboard updates
   - Verify table displays data

2. **Error Handling**
   - Upload `malformed.txt`
   - Verify error messages
   - Check valid records still process

3. **Large File**
   - Upload `large_file.txt`
   - Verify incremental progress
   - Check all records saved

## Troubleshooting

### Backend Tests Failing

```bash
# Clean reinstall
rm -rf venv
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Clear cache
rm -rf .pytest_cache
pytest --cache-clear
```

### Frontend Tests Failing

```bash
# Clean install
rm -rf node_modules package-lock.json
npm install

# Clear cache
npx vitest --clearCache
```

### Database Test Issues

Tests use SQLite in-memory database. Each test gets fresh state:

```python
@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
```

## Best Practices

1. Test isolation - each test independent
2. Fast tests - use mocks for slow operations
3. Descriptive names - explain what's tested
4. One assertion per test - focus on single behavior
5. Test interfaces - not implementation details

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Tests
on: [push, pull_request]

jobs:
  backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
      - run: pip install -r backend/requirements.txt
      - run: cd backend && pytest --cov=app
  
  frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-node@v2
      - run: cd frontend && npm install
      - run: cd frontend && npm test -- --run
```

## Resources

- [Pytest Docs](https://docs.pytest.org/)
- [Vitest Docs](https://vitest.dev/)
- [Testing Library](https://testing-library.com/)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)

---

For issues, see main README.md or open GitHub issue.
