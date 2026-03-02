# URL Shortener Microservice

A production-ready URL shortening microservice built with FastAPI, PostgreSQL, Redis, and Kafka.

## Features

- ✅ Fast API creation and retrieval
- ✅ Custom short codes
- ✅ URL analytics and click tracking
- ✅ Redis caching for performance
- ✅ Kafka for event streaming
- ✅ PostgreSQL for persistence
- ✅ Horizontal scaling with Kubernetes
- ✅ Docker containerization
- ✅ Comprehensive API documentation
- ✅ Rate limiting
- ✅ Background workers
- ✅ Full test coverage

## Technology Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Cache**: Redis
- **Message Queue**: Kafka
- **Container**: Docker & Docker Compose
- **Orchestration**: Kubernetes
- **Web Server**: Nginx
- **Testing**: Pytest

## Project Structure

```
url-shortener/
├── src/                          # Application source code
│   ├── api/                      # API endpoints
│   │   └── v1/                   # API version 1
│   │       └── endpoints/        # Route handlers
│   ├── core/                     # Core configuration
│   │   ├── config/              # Application settings
│   │   ├── logging/             # Logging setup
│   │   └── security/            # Security utilities
│   ├── db/                       # Database layer
│   │   ├── models/              # SQLAlchemy ORM models
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── repositories/        # Database repositories
│   │   └── migrations/          # Alembic migrations
│   ├── services/                 # Business logic
│   │   ├── url/                 # URL service
│   │   ├── cache/               # Cache service
│   │   └── messaging/           # Message broker service
│   ├── middleware/              # Request/response middleware
│   ├── exceptions/              # Custom exceptions
│   ├── utils/                   # Utility functions
│   ├── workers/                 # Background tasks
│   └── main.py                  # Application entry point
├── tests/                        # Test suites
│   ├── unit/                    # Unit tests
│   ├── integration/             # Integration tests
│   └── fixtures/                # Test fixtures
├── docker/                       # Docker configuration
│   ├── Dockerfile              # Production image
│   ├── Dockerfile.dev          # Development image
│   ├── Dockerfile.worker       # Worker image
│   └── nginx/                  # Nginx config
├── kubernetes/                  # Kubernetes manifests
├── scripts/                     # Utility scripts
├── docs/                        # Documentation
├── docker-compose.yml          # Development compose
├── docker-compose.prod.yml     # Production compose
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.11+
- PostgreSQL 16+
- Redis 7+
- Kafka 7.5+

### Local Development

1. Clone the repository:
```bash
git clone <repository>
cd url-shortener
```

2. Create environment file:
```bash
cp .env.example .env
```

3. Start services with Docker Compose:
```bash
docker-compose up -d
```

4. Run migrations:
```bash
docker-compose exec api alembic upgrade head
```

5. Access the API:
- API Docs: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

### API Endpoints

#### Create Short URL
```
POST /api/v1/urls
Content-Type: application/json

{
  "original_url": "https://example.com/very/long/url",
  "custom_code": "abc123",  # Optional
  "title": "Example",
  "expires_at": "2025-12-31T23:59:59"
}
```

#### Get URL Details
```
GET /api/v1/urls/{short_code}
```

#### Get Analytics
```
GET /api/v1/analytics/{short_code}
```

#### List URLs
```
GET /api/v1/urls?skip=0&limit=100
```

#### Delete URL
```
DELETE /api/v1/urls/{short_code}
```

## Running Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=src

# Unit tests only
pytest tests/unit/

# Integration tests
pytest tests/integration/
```

## Database Migrations

Using Alembic for schema management:

```bash
# Create migration
alembic revision --autogenerate -m "migration message"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Deployment

### Docker Build

```bash
docker build -f docker/Dockerfile -t url-shortener:latest .
```

### Kubernetes Deployment

```bash
kubectl apply -f kubernetes/
```

### Environment Variables

See [.env.example](.env.example) for all configuration options.

## Production Considerations

- [ ] Use strong SECRET_KEY
- [ ] Enable HTTPS/TLS
- [ ] Configure MySQL/PostgreSQL backups
- [ ] Set up Redis persistence
- [ ] Configure Kafka replication
- [ ] Enable database connection pooling
- [ ] Set up monitoring and alerting
- [ ] Configure log aggregation
- [ ] Set up distributed tracing
- [ ] Enable CORS correctly for your domain
- [ ] Use environment-specific configurations

## Monitoring & Logging

The application includes:
- Access logging for all requests
- Error logging with stack traces
- Application-level logging
- Prometheus metrics (ready to integrate)
- Health check endpoints

## Contributing

1. Create a feature branch
2. Make your changes
3. Write/update tests
4. Run linting and tests
5. Submit a pull request

## License

MIT License
