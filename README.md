# User Data Management System

A modern web application that fetches realistic fake user data from FakerAPI and stores it in PostgreSQL using Celery for background task processing. Features a beautiful FastAPI web interface with real-time data management capabilities.

## 🚀 Features

- **🎯 Smart Data Fetching**: Fetches realistic user data, addresses, and credit cards from FakerAPI
- **⚡ Async Task Processing**: Celery-powered background tasks with Redis broker
- **🖥️ Modern Web Interface**: Beautiful FastAPI-based dashboard and admin panel
- **🗄️ Robust Database**: PostgreSQL with SQLAlchemy ORM and proper relationships
- **🐳 Full Containerization**: Complete Docker Compose setup for easy deployment
- **🔄 Real-time Management**: Interactive admin interface for data fetching and deletion
- **📊 Live Monitoring**: Task monitoring with Flower and comprehensive statistics
- **🧪 Testing Suite**: Comprehensive pytest-based testing framework

## 📋 Table of Contents

- [Quick Start](#quick-start)
- [Web Interface](#web-interface)
- [API Endpoints](#api-endpoints)
- [Development](#development)
- [Task Management](#task-management)
- [Testing](#testing)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- Git

### 1. Clone and Start

```bash
git clone <repository-url>
cd user-data-management-system
docker-compose up -d
```

### 2. Access the Application

- **🏠 Main Dashboard**: http://localhost:8000
- **⚙️ Admin Interface**: http://localhost:8000/admin
- **📚 API Documentation**: http://localhost:8000/docs
- **🌸 Task Monitoring**: http://localhost:5555

### 3. Quick Test

```bash
# Verify everything works with a test run
docker-compose exec web python -m pytest tests/ --disable-warnings
# Expected output: ===== 36 passed =====
```

**Or test the web interface:**
1. Open http://localhost:8000/admin
2. Click **"Fetch All Data"** to populate the database
3. View the results at http://localhost:8000

### 4. Stop the Application

```bash
docker-compose down
```

## 🖥️ Web Interface

### Dashboard (http://localhost:8000)
- **Statistics Overview**: Total users, addresses, credit cards
- **Recent Users**: Latest added users with details
- **Navigation**: Easy access to all features

### Admin Interface (http://localhost:8000/admin)
- **🟢 Fetch Users**: Creates 20 realistic users from FakerAPI
- **🟡 Fetch Addresses**: Adds addresses for ALL users (1-3 per user)
- **🟠 Fetch Credit Cards**: Generates credit cards for ALL users (1-2 per user)
- **🔵 Fetch All Data**: Runs all fetch tasks together
- **🔴 Delete All Data**: Safely removes all data with confirmation
- **📊 Real-time Feedback**: Task status and completion messages

### User Management (http://localhost:8000/users)
- **User Listing**: Paginated view of all users
- **User Details**: Individual user pages with addresses and credit cards
- **Search & Filter**: Easy data exploration

## 📚 API Endpoints

### Data Retrieval
```bash
# Get application statistics
GET /api/stats

# List users (paginated)
GET /api/users?skip=0&limit=10

# Get specific user with related data
GET /api/users/{user_id}

# List credit cards
GET /api/credit-cards

# Get user's credit cards
GET /api/credit-cards/user/{user_id}
```

### Task Management
```bash
# Trigger data fetching
POST /api/tasks/fetch-users
POST /api/tasks/fetch-addresses
POST /api/tasks/fetch-credit-cards
POST /api/tasks/fetch-all

# Data deletion
POST /api/tasks/delete-all
DELETE /api/users
DELETE /api/users/{user_id}
DELETE /api/addresses
DELETE /api/credit-cards
```

### Example Usage
```bash
# Get current statistics
curl http://localhost:8000/api/stats

# Fetch new users
curl -X POST http://localhost:8000/api/tasks/fetch-users

# Get all users
curl http://localhost:8000/api/users
```

## 🛠️ Development

### Local Development Setup

1. **Create Virtual Environment**:
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

2. **Install Dependencies**:
```bash
pip install -r requirements.txt
pip install pre-commit
pre-commit install
```

3. **Start Database Services**:
```bash
docker-compose up postgres redis -d
```

4. **Initialize Database**:
```bash
python -c "from src.database import db_manager; db_manager.create_tables()"
```

5. **Run Services Locally**:
```bash
# Terminal 1: Web Server
uvicorn src.web.app:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2: Celery Worker
celery -A src.celery_app worker --loglevel=info --concurrency=2

# Terminal 3: Celery Beat Scheduler
celery -A src.celery_app beat --loglevel=info

# Terminal 4: Flower Monitoring (Optional)
celery -A src.celery_app flower --port=5555
```

### Code Quality Tools

```bash
# Format code
black src/ tests/
isort src/ tests/

# Lint code
flake8 src/ tests/
mypy src/

# Run pre-commit checks
pre-commit run --all-files
```

## ⏰ Task Management

### Automatic Scheduling

The system runs periodic tasks automatically:

- **Users**: Every 30 minutes (fetches 20 users)
- **Addresses**: Every hour (adds addresses for users needing them)
- **Credit Cards**: Every 2 hours (adds cards for users needing them)

### Manual Task Execution

Via Web Interface (Recommended):
- Use the Admin Interface at http://localhost:8000/admin

Via Command Line:
```bash
# Access worker container
docker-compose exec celery_worker bash

# Run specific tasks
celery -A src.celery_app call src.tasks.user_tasks.fetch_and_store_users
celery -A src.celery_app call src.tasks.address_tasks.fetch_and_store_addresses_for_users
```

### Task Monitoring

- **Flower UI**: http://localhost:5555
- **Admin Interface**: Real-time task status
- **Logs**: `docker-compose logs celery_worker`

## 🧪 Testing

All tests are designed to run in Docker containers for consistent, isolated testing. The test suite includes 36 comprehensive tests covering all application components.

### Prerequisites

Ensure all containers are running:
```bash
docker-compose up -d
```

### Running Tests Through Docker

#### Basic Test Commands

```bash
# Run all tests (36 tests)
docker-compose exec web python -m pytest tests/

# Run tests with verbose output
docker-compose exec web python -m pytest tests/ -v

# Run tests without warnings (recommended)
docker-compose exec web python -m pytest tests/ --disable-warnings

# Run tests with coverage report
docker-compose exec web python -m pytest tests/ --cov=src

# Generate HTML coverage report
docker-compose exec web python -m pytest tests/ --cov=src --cov-report=html
```

#### Running Specific Test Categories

```bash
# API client tests (7 tests)
docker-compose exec web python -m pytest tests/test_api_clients.py -v

# Database model tests (12 tests)
docker-compose exec web python -m pytest tests/test_models.py -v

# Web API tests (17 tests)
docker-compose exec web python -m pytest tests/test_web_api.py -v

# Run specific test class
docker-compose exec web python -m pytest tests/test_models.py::TestUser -v

# Run specific test method
docker-compose exec web python -m pytest tests/test_models.py::TestUser::test_create_user -v
```

#### Advanced Test Options

```bash
# Short traceback on failures
docker-compose exec web python -m pytest tests/ --tb=short

# Stop after first failure
docker-compose exec web python -m pytest tests/ -x

# Stop after N failures
docker-compose exec web python -m pytest tests/ --maxfail=3

# Run only failed tests from last run
docker-compose exec web python -m pytest tests/ --lf

# Run tests with timing information
docker-compose exec web python -m pytest tests/ --durations=10
```

### Development Testing

Quick commands for development:

```bash
# Fast test run during development
docker-compose exec web python -m pytest tests/ --disable-warnings --tb=short

# Watch for changes and rerun tests
docker-compose exec web python -m pytest tests/ -f

# Test specific component you're working on
docker-compose exec web python -m pytest tests/test_models.py::TestUser -v --disable-warnings
```

### Test Coverage

View detailed coverage information:

```bash
# Generate HTML coverage report
docker-compose exec web python -m pytest tests/ --cov=src --cov-report=html

# View coverage in terminal with missing lines
docker-compose exec web python -m pytest tests/ --cov=src --cov-report=term-missing

# Coverage for specific module
docker-compose exec web python -m pytest tests/test_models.py --cov=src.models --cov-report=term-missing
```

Open `htmlcov/index.html` in your browser to view the detailed HTML coverage report.

### Test Structure

- **`tests/test_api_clients.py`**: FakerAPI integration tests (7 tests)
  - Client initialization and configuration
  - API response handling and error cases
  - Data fetching and validation

- **`tests/test_models.py`**: Database model tests (12 tests)
  - User, Address, and CreditCard model creation
  - Relationships and cascade operations
  - Data validation and constraints

- **`tests/test_web_api.py`**: Web interface tests (17 tests)
  - FastAPI endpoints and responses
  - Dashboard and admin interface
  - Error handling and pagination

- **`tests/conftest.py`**: Test configuration and fixtures
  - Database setup and teardown
  - Test data generation
  - Isolation and cleanup

### Test Database

Tests use SQLite in-memory database for:
- ⚡ **Fast execution**: No disk I/O overhead
- 🔒 **Perfect isolation**: Each test gets clean state
- 🐳 **Container compatibility**: Works seamlessly in Docker
- 🧪 **Reliable testing**: No external dependencies

## 🚀 Deployment

### Production Deployment

1. **Create Production Environment**:
```bash
cp .env.example .env
# Edit with production values
```

2. **Deploy with Production Compose**:
```bash
docker-compose -f docker-compose.prod.yml up -d
```

3. **Production Features**:
- Multi-worker web server
- Optimized Celery configuration
- Resource limits and health checks
- Redis authentication
- Proper logging and monitoring

### Environment Variables

Key configuration options:
```bash
# Database
DB_HOST=postgres
DB_PORT=5432
DB_USERNAME=postgres
DB_PASSWORD=your-secure-password
DB_NAME=user_data

# Redis
REDIS_HOST=redis
REDIS_PORT=6379

# Application
DEBUG=false
LOG_LEVEL=INFO
```

### Container Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Interface │    │  Celery Worker  │    │  Celery Beat    │
│   (FastAPI)     │    │   (Background   │    │  (Scheduler)    │
│   Port: 8000    │    │     Tasks)      │    │                 │
└─────────┬───────┘    └─────────┬───────┘    └─────────┬───────┘
          │                      │                      │
          │              ┌───────▼───────┐              │
          │              │     Redis     │◄─────────────┘
          │              │   (Broker)    │
          │              │   Port: 6379  │
          │              └───────────────┘
          │
          │              ┌───────────────┐
          └──────────────►   PostgreSQL  │
                         │   (Database)  │
                         │   Port: 5432  │
                         └───────────────┘
```

## 🔧 Troubleshooting

### Common Issues

1. **Port Conflicts**:
```bash
# Check ports
netstat -tulpn | grep :8000
netstat -tulpn | grep :5432

# Change ports in docker-compose.yml if needed
```

2. **Database Connection**:
```bash
# Check PostgreSQL
docker-compose logs postgres

# Restart if needed
docker-compose restart postgres
```

3. **Celery Tasks Not Running**:
```bash
# Check worker logs
docker-compose logs celery_worker

# Check Redis connection
docker-compose logs redis

# Restart worker
docker-compose restart celery_worker
```

4. **API Rate Limiting**:
- FakerAPI may have rate limits
- Check logs for HTTP 429 responses
- Reduce task frequency if needed

### Performance Optimization

- **Celery Workers**: Adjust `--concurrency` based on CPU cores
- **Database**: Add indexes for frequently queried fields
- **Redis**: Monitor memory usage and configure persistence
- **Web Server**: Use multiple workers in production

### Useful Commands

```bash
# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f web
docker-compose logs -f celery_worker

# Monitor resource usage
docker stats

# Restart specific service
docker-compose restart web

# Rebuild containers
docker-compose build --no-cache
```

### Health Checks

```bash
# Check service status
docker-compose ps

# Test web interface
curl http://localhost:8000/api/stats

# Test task system
curl -X POST http://localhost:8000/api/tasks/fetch-users
```

## 📊 Data Sources

### FakerAPI Integration

The system uses FakerAPI (fakerapi.it) for realistic test data:

- **Users**: Names, emails, usernames, phones, websites
- **Addresses**: Streets, cities, countries, coordinates, zip codes
- **Credit Cards**: Realistic card numbers by type (Visa, Mastercard, etc.)

### Data Relationships

- Users can have multiple addresses (1-3 per user)
- Users can have multiple credit cards (1-2 per user)
- All data includes timestamps for tracking
- Foreign key constraints ensure data integrity

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes and test them
4. Run code quality checks: `black src/ && flake8 src/`
5. Run tests: `python -m pytest`
6. Commit: `git commit -m 'Add amazing feature'`
7. Push: `git push origin feature/amazing-feature`
8. Open a Pull Request

## 📞 Support

- **Issues**: Create GitHub issues for bugs or feature requests
- **Documentation**: Check this README and API docs at `/docs`
- **Logs**: Use `docker-compose logs` for troubleshooting

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

**Built with ❤️ using Python, FastAPI, Celery, PostgreSQL, Redis, and Docker**

🎯 **Perfect for development, testing, and learning modern web application architecture!**