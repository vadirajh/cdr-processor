#!/bin/bash

echo "================================"
echo "CDR Processing System Test Suite"
echo "================================"
echo ""

echo "1. Running Backend Tests..."
echo "----------------------------"
docker-compose exec backend pytest tests/ -v

echo ""
echo "2. Running Frontend Tests..."
echo "----------------------------"
docker-compose exec frontend npm test -- --run

echo ""
echo "3. Test Summary"
echo "----------------------------"
echo "Check coverage reports:"
echo "  - Backend: backend/htmlcov/index.html"
echo "  - Frontend: frontend/coverage/index.html"
