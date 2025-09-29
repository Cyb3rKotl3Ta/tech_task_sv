# User Data Management System

A modern, scalable web application for managing user data with automatic data fetching from external APIs. Built with FastAPI, Celery, PostgreSQL, and Redis.

## 🏗️ Architecture

The project follows **Clean Architecture** principles with **SOLID** design patterns:

### 📁 Project Structure

```
src/
├── api_clients/          # External API clients
│   ├── base.py          # Base API client with retry logic
│   └── faker_api.py     # FakerAPI client implementation
├── celery/              # Celery configuration
│   ├── app.py           # Celery app and beat schedule
│   └── registry.py      # Task registration
├── cli/                 # Command-line interface
│   └── main.py          # CLI commands
├── config/              # Application configuration
│   └── settings.py      # Environment-based settings
├── controllers/         # Web controllers (MVC)
│   ├── admin_controller.py
│   ├── task_controller.py
│   └── user_controller.py
├── database/            # Database management
│   └── manager.py       # Database connection manager
├── interfaces/          # Abstract interfaces
│   ├── api_client.py    # API client interface
│   ├── repository.py    # Repository interfaces
│   └── service.py       # Service interfaces
├── models/              # SQLAlchemy models
│   ├── address.py
│   ├── base.py
│   ├── credit_card.py
│   └── user.py
├── repositories/        # Data access layer
│   ├── address_repository.py
│   ├── credit_card_repository.py
│   └── user_repository.py
├── services/            # Business logic layer
│   ├── address_service.py
│   ├── credit_card_service.py
│   └── user_service.py
├── tasks/               # Celery background tasks
│   ├── address_tasks.py
│   ├── credit_card_tasks.py
│   └── user_tasks.py
├── web/                 # Web interface
│   ├── app.py           # FastAPI application
│   ├── schemas.py       # Pydantic schemas
│   └── templates/       # HTML templates
├── container.py         # Dependency injection container
└── __main__.py          # Application entry point
```

## 🚀 Features

- **Automatic Data Fetching**: Fetches users, addresses, and credit cards from FakerAPI
- **Background Processing**: Uses Celery for asynchronous task processing
- **RESTful API**: Complete REST API with FastAPI
- **Web Interface**: Modern, responsive web UI with Bootstrap
- **Database Management**: PostgreSQL with SQLAlchemy ORM
- **Task Scheduling**: Automated data fetching with Celery Beat
- **Monitoring**: Flower for Celery task monitoring
- **Clean Architecture**: SOLID principles with dependency injection
- **Comprehensive Testing**: 36 tests with 58.65% code coverage

## 🛠️ Technology Stack

- **Backend**: FastAPI, Python 3.11+
- **Database**: PostgreSQL 15
- **Message Broker**: Redis 7
- **Task Queue**: Celery
- **ORM**: SQLAlchemy
- **Frontend**: HTML5, Bootstrap 5, Jinja2
- **Containerization**: Docker, Docker Compose
- **Testing**: pytest, pytest-cov
- **Code Quality**: Black, flake8

## 📋 Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Synergy_Way
```

### 2. Start the Application

```bash
# Start all services
docker-compose up -d

# Check service status
docker-compose ps
```

### 3. Access the Application

- **Web Interface**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Celery Monitoring**: http://localhost:5555
- **Admin Panel**: http://localhost:8000/admin

## 🔧 Development

### Local Development Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run database migrations
python -m src.cli.main init-db

# Start development server
python -m src.cli.main web --reload
```

### Running Tests

```bash
# Run all tests
docker-compose exec web python -m pytest tests/ --disable-warnings

# Run with coverage
docker-compose exec web python -m pytest tests/ --cov=src --cov-report=html

# Expected output: 36 tests passed
```

### Code Quality

```bash
# Format code
docker-compose exec web black src/ tests/ --line-length=88

# Lint code
docker-compose exec web flake8 src/ tests/ --max-line-length=88
```

## 📊 API Endpoints

### Statistics
- `GET /api/stats` - Get system statistics

### Users
- `GET /api/users` - List users with pagination
- `GET /api/users/{user_id}` - Get user details
- `DELETE /api/users/{user_id}` - Delete user and related data

### Addresses
- `GET /api/addresses` - List addresses
- `GET /api/addresses?user_id={id}` - Filter by user

### Credit Cards
- `GET /api/credit-cards` - List credit cards
- `GET /api/credit-cards?user_id={id}` - Filter by user

### Tasks
- `POST /api/tasks/fetch-users` - Fetch users from API
- `POST /api/tasks/fetch-addresses` - Fetch addresses for users
- `POST /api/tasks/fetch-credit-cards` - Generate credit cards
- `POST /api/tasks/fetch-all` - Fetch all data
- `POST /api/tasks/delete-all` - Delete all data

## 🎯 Usage Examples

### Fetch Data via API

```bash
# Fetch users
curl -X POST http://localhost:8000/api/tasks/fetch-users

# Fetch addresses (automatically fetches users first)
curl -X POST http://localhost:8000/api/tasks/fetch-addresses

# Get statistics
curl http://localhost:8000/api/stats
```

### CLI Commands

```bash
# Start web server
python -m src.cli.main web --host 0.0.0.0 --port 8000

# Start Celery worker
python -m src.cli.main worker --concurrency 2

# Start Celery beat scheduler
python -m src.cli.main beat

# Initialize database
python -m src.cli.main init-db

# Check configuration
python -m src.cli.main check-config
```

## 🏛️ Architecture Principles

### SOLID Principles

- **Single Responsibility**: Each class has one reason to change
- **Open/Closed**: Open for extension, closed for modification
- **Liskov Substitution**: Derived classes are substitutable for base classes
- **Interface Segregation**: Clients depend only on interfaces they use
- **Dependency Inversion**: Depend on abstractions, not concretions

### Clean Architecture Layers

1. **Interfaces**: Abstract base classes defining contracts
2. **Repositories**: Data access layer with database operations
3. **Services**: Business logic layer with domain operations
4. **Controllers**: Presentation layer handling HTTP requests
5. **Container**: Dependency injection for loose coupling

## 🔄 Data Flow

1. **User triggers task** → Task Controller
2. **Task queued** → Celery Worker
3. **API call made** → FakerAPI Client
4. **Data processed** → Service Layer
5. **Data stored** → Repository Layer
6. **Database updated** → PostgreSQL
7. **Result returned** → User Interface

## 📈 Monitoring

### Celery Monitoring
- **Flower**: http://localhost:5555
- **Task Status**: Real-time task monitoring
- **Worker Status**: Worker health and performance

### Application Logs
```bash
# View web application logs
docker-compose logs web

# View Celery worker logs
docker-compose logs celery_worker

# View all logs
docker-compose logs
```

## 🧪 Testing

### Test Structure
- **36 tests** covering all major functionality
- **58.65% code coverage** with comprehensive test scenarios
- **Unit tests** for models, services, and API clients
- **Integration tests** for web API endpoints

### Running Tests
```bash
# Run all tests
docker-compose exec web python -m pytest tests/ --disable-warnings

# Run specific test file
docker-compose exec web python -m pytest tests/test_models.py -v

# Run with coverage report
docker-compose exec web python -m pytest tests/ --cov=src --cov-report=term-missing
```

## 🚀 Deployment

### Production Deployment

```bash
# Use production docker-compose
docker-compose -f docker-compose.prod.yml up -d

# Scale workers
docker-compose -f docker-compose.prod.yml up -d --scale celery_worker=3
```

### Environment Variables

```bash
# Database
DB_HOST=postgres
DB_PORT=5432
DB_USERNAME=postgres
DB_PASSWORD=password
DB_NAME=user_data

# Redis
REDIS_HOST=redis
REDIS_PORT=6379

# Application
DEBUG=false
LOG_LEVEL=INFO
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and ensure they pass
5. Format code with Black
6. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions:
- Check the API documentation at http://localhost:8000/docs
- Review the logs: `docker-compose logs`
- Monitor Celery tasks: http://localhost:5555

---

**Built with ❤️ using FastAPI, Celery, and Clean Architecture principles**