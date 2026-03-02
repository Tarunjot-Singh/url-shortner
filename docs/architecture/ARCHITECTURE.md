# URL Shortener - System Architecture

## Overview

The URL Shortener is a production-ready microservice built with FastAPI following a layered architecture pattern. It provides URL shortening, custom codes, analytics tracking, and event streaming capabilities.

---

## High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                             │
│         (Web Browser, Mobile App, API Client)                   │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTP/HTTPS
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      NGINX REVERSE PROXY                         │
│              (Load Balancing, SSL/TLS Termination)              │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                     FASTAPI APPLICATION                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Middleware Layer (CORS, Auth, Rate Limiting, Logging)   │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  API Routes (v1: URL, Admin, Analytics)                   │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Service Layer (Business Logic)                           │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Repository Layer (Data Access)                           │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────┬────────────────┬────────────────┬────────────────────┘
         │                │                │
         ▼                ▼                ▼
    ┌────────┐       ┌────────┐       ┌────────┐
    │   DB   │       │ Redis  │       │ Kafka  │
    │ (Async)│       │ Cache  │       │ Events │
    └────────┘       └────────┘       └────────┘
         │
         ▼
    ┌────────────┐
    │ PostgreSQL │
    │ 16+        │
    └────────────┘
```

---

## Layered Architecture

### 1. **Presentation Layer (API)**
```
API Layer (/src/api)
├── v1/
│   └── endpoints/
│       ├── url_router.py         (POST /urls, GET /urls/{code})
│       ├── analytics_router.py   (GET /analytics)
│       └── admin_router.py       (Admin operations)
└── Request/Response Models (Pydantic)
```

**Responsibilities:**
- Handle HTTP requests and responses
- Request validation with Pydantic schemas
- Route definitions and OpenAPI documentation
- Error handling and status codes

---

### 2. **Service Layer (Business Logic)**
```
Service Layer (/src/services)
├── url/
│   └── service.py               (URLService)
│       ├── create_short_url()
│       ├── get_url()
│       ├── update_url()
│       └── delete_url()
├── cache/
│   └── redis.py                 (RedisCache)
│       ├── get()
│       ├── set()
│       └── delete()
└── messaging/
    └── kafka.py                 (KafkaProducer)
        ├── publish_event()
        └── send_analytics()
```

**Responsibilities:**
- Core business logic implementation
- URL generation and validation
- Cache management
- Event publishing
- Cross-cutting concerns orchestration

---

### 3. **Repository Layer (Data Access)**
```
Repository Layer (/src/db/repositories)
├── base.py                      (BaseRepository)
│   ├── get()
│   ├── create()
│   ├── update()
│   └── delete()
└── url.py                       (URLRepository)
    ├── get_by_short_code()
    ├── get_by_user()
    └── get_active_urls()
```

**Responsibilities:**
- Database queries abstraction
- ORM operations with SQLAlchemy
- Data access patterns
- Query optimization through indexes

---

### 4. **Data Layer (Models & Schema)**
```
Data Layer (/src/db)
├── models/
│   └── url.py                   (SQLAlchemy ORM Model)
│       ├── id (UUID Primary Key)
│       ├── short_code (Unique)
│       ├── original_url
│       ├── is_active
│       ├── click_count
│       └── timestamps
├── schemas/
│   └── url.py                   (Pydantic Validation Schemas)
│       ├── URLCreateRequest
│       ├── URLResponse
│       └── URLDetailResponse
└── database.py                  (Connection Management)
    ├── AsyncEngine
    ├── AsyncSessionLocal
    └── get_db() (Dependency)
```

**Responsibilities:**
- Database model definitions
- Data validation schemas
- Connection pooling
- Transaction management

---

### 5. **Infrastructure Layer**
```
Infrastructure Layer (/src/core)
├── config/
│   └── settings.py              (Pydantic Settings)
│       ├── Database config
│       ├── Redis config
│       ├── Kafka config
│       └── Security settings
├── logging/
│   └── logger.py                (Logging setup)
├── security/
│   └── jwt.py                   (JWT authentication)
└── exceptions/
    └── exceptions.py            (Custom exceptions)
```

**Responsibilities:**
- Environment configuration
- Logging setup
- Security utilities
- Custom exception classes

---

## Request-Response Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│  CLIENT: POST /api/v1/urls                                      │
│  {                                                               │
│    "original_url": "https://example.com/long/path",            │
│    "custom_code": null,                                         │
│    "expires_at": "2026-12-31T23:59:59Z"                        │
│  }                                                               │
└────────────────────┬──────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│  MIDDLEWARE                                                      │
│  ├─ RateLimitMiddleware (Check limits)                          │
│  ├─ LoggingMiddleware (Log request)                             │
│  └─ ExceptionMiddleware (Catch errors)                          │
└────────────────────┬──────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│  API ROUTER: create_short_url()                                 │
│  ├─ Validate request with Pydantic                             │
│  └─ Get DB session dependency                                  │
└────────────────────┬──────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│  SERVICE LAYER: URLService.create_short_url()                  │
│  ├─ Generate or validate short_code                            │
│  ├─ Check Redis cache for duplicates                           │
│  └─ Prepare URL data                                           │
└────────────────────┬──────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│  REPOSITORY LAYER: URLRepository.create()                       │
│  ├─ Execute INSERT SQL                                         │
│  └─ Commit transaction                                         │
└────────────┬─────────────────────────────────────────────────┘
             │
    ┌────────┴──────────┐
    ▼                   ▼
  ┌──────┐         ┌──────────┐
  │  DB  │         │  Kafka   │
  │      │         │ PRODUCER │
  │Save  │         │ (async)  │
  │Data  │         │ -event   │
  └──────┘         └──────────┘
    ▼                   ▼
    │              ┌─────────┐
    │              │ Workers │
    │              │(Consumer)
    │              └─────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│  RESPONSE: 201 Created                                          │
│  {                                                               │
│    "id": "uuid-1234",                                           │
│    "short_code": "abc123",                                      │
│    "original_url": "https://example.com/long/path",            │
│    "short_url": "https://short.local/abc123",                  │
│    "created_at": "2026-02-28T10:00:00Z"                        │
│  }                                                               │
└─────────────────────────────────────────────────────────────────┘
```

---

## Component Diagram

```
┌──────────────────────────────────────────────────┐
│          FASTAPI APPLICATION CORE                │
├──────────────────────────────────────────────────┤
│                                                  │
│  ┌────────────────────────────────────────────┐ │
│  │         MIDDLEWARE STACK                    │ │
│  ├────────────────────────────────────────────┤ │
│  │ • ExceptionMiddleware                      │ │
│  │ • LoggingMiddleware                        │ │
│  │ • RateLimitMiddleware                      │ │
│  │ • CORSMiddleware                           │ │
│  │ • TrustedHostMiddleware                    │ │
│  └────────────────────────────────────────────┘ │
│                                                  │
│  ┌────────────────────────────────────────────┐ │
│  │           API ROUTERS (v1)                  │ │
│  ├────────────────────────────────────────────┤ │
│  │ • URLRouter (CRUD operations)              │ │
│  │ • AnalyticsRouter (Stats & reports)        │ │
│  │ • AdminRouter (Admin operations)           │ │
│  └────────────────────────────────────────────┘ │
│                                                  │
│  ┌────────────────────────────────────────────┐ │
│  │         SERVICE LAYER                       │ │
│  ├────────────────────────────────────────────┤ │
│  │ • URLService (Business logic)              │ │
│  │ • AnalyticsService (Analytics logic)       │ │
│  │ • CacheService (Redis operations)          │ │
│  │ • MessageService (Kafka operations)        │ │
│  └────────────────────────────────────────────┘ │
│                                                  │
│  ┌────────────────────────────────────────────┐ │
│  │      REPOSITORY LAYER (Data Access)        │ │
│  ├────────────────────────────────────────────┤ │
│  │ • BaseRepository (Generic CRUD)            │ │
│  │ • URLRepository (URL-specific queries)     │ │
│  │ • AnalyticsRepository (Analytics queries)  │ │
│  └────────────────────────────────────────────┘ │
│                                                  │
└──────────────────────────────────────────────────┘
         │                    │
         ▼                    ▼
    ┌─────────┐          ┌──────────┐
    │PostgreSQL          │Redis &   │
    │Database │          │Kafka     │
    └─────────┘          └──────────┘
```

---

## Data Model (Entity-Relationship)

```
┌──────────────────────────┐
│         URLs             │
├──────────────────────────┤
│ id (UUID)         [PK]   │
│ short_code (String) [UK] │
│ original_url (Text)      │
│ title (String)           │
│ description (Text)       │
│ click_count (Int)        │
│ last_accessed (DateTime) │
│ is_active (Boolean)      │
│ created_at (DateTime)    │
│ updated_at (DateTime)    │
│ expires_at (DateTime)    │
│ user_id (String)  [FK]   │
│ organization_id (String) │
│ tags (JSON String)       │
└──────────────────────────┘
         │
         │ Indexes
         ├─ idx_short_code
         ├─ idx_user_id
         ├─ idx_created_at
         └─ idx_expires_at
```

---

## External Service Integration

### PostgreSQL Database
- **Role**: Primary data persistence
- **Connection**: AsyncPG (async PostgreSQL driver)
- **Pool Size**: 20 connections
- **Recycle**: 3600 seconds
- **Location**: `postgresql+asyncpg://user:pass@postgres:5432/urlshortener`

### Redis Cache
- **Role**: URL lookup cache, session storage
- **TTL**: 3600 seconds (configurable)
- **Pool Size**: 10 connections
- **Location**: `redis://redis:6379/0`

### Kafka Message Queue
- **Role**: Event streaming for analytics and async processing
- **Topics**: 
  - `url.analytics` - URL analytics events
  - `url.events` - General URL events
- **Brokers**: `kafka:9092`
- **Consumer Group**: `url-shortener-group`

---

## Deployment Architecture

### Docker Compose Services

```
┌─────────────────┐
│  nginx:alpine   │  Port 80/443 - Reverse Proxy
└────────┬────────┘
         │
    ┌────┴─────────────────┬──────────────────┬────────┐
    ▼                      ▼                  ▼        ▼
┌──────────┐        ┌──────────┐      ┌────────┐  ┌────────┐
│FastAPI   │        │FastAPI   │      │Postgres│  │Redis   │
│API       │        │Worker    │      │16      │  │7       │
│          │        │(Celery/  │      │        │  │        │
│          │        │Kafka)    │      │        │  │        │
└──────────┘        └──────────┘      └────────┘  └────────┘
    │                   │
    └───────┬───────────┘
            ▼
    ┌──────────────────┐
    │Kafka + Zookeeper│
    │(Message Queue)  │
    └──────────────────┘
```

---

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Framework** | FastAPI 0.104.1 | Web framework |
| **Server** | Uvicorn | ASGI server |
| **Database** | PostgreSQL 16 | Primary datastore |
| **ORM** | SQLAlchemy 2.0 | Database abstraction |
| **Async Driver** | AsyncPG | Async DB driver |
| **Cache** | Redis 7 | Caching layer |
| **Message Queue** | Kafka 7.5 | Event streaming |
| **Reverse Proxy** | Nginx | Load balancing |
| **Validation** | Pydantic 2.5 | Data validation |
| **Authentication** | Python-Jose | JWT tokens |
| **HTTP Client** | HTTPX | Async HTTP |
| **Testing** | Pytest | Unit/integration tests |
| **Containerization** | Docker | App packaging |
| **Orchestration** | Docker Compose | Local orchestration |

---

## Security Architecture

```
┌───────────────────────────────────────┐
│     TrustedHost Middleware            │
│   (Restrict to allowed hosts)         │
└───────────┬───────────────────────────┘
            │
            ▼
┌───────────────────────────────────────┐
│     CORS Middleware                   │
│   (Cross-Origin Resource Sharing)     │
└───────────┬───────────────────────────┘
            │
            ▼
┌───────────────────────────────────────┐
│     Rate Limiting Middleware          │
│   (100 req/60s per user)              │
└───────────┬───────────────────────────┘
            │
            ▼
┌───────────────────────────────────────┐
│     JWT Authentication                │
│   (HS256 algorithm)                   │
│   (30 min token expiry)               │
└───────────┬───────────────────────────┘
            │
            ▼
┌───────────────────────────────────────┐
│     Route Handler                     │
└───────────────────────────────────────┘
```

---

## Scalability Considerations

### Horizontal Scaling
- **Stateless API**: Multiple FastAPI instances behind load balancer
- **Database**: Connection pooling (SQLAlchemy)
- **Cache**: Redis cluster support
- **Message Queue**: Kafka partitioning for parallel processing

### Performance Optimizations
- **Caching**: Redis cache for frequently accessed URLs
- **Database Indexing**: Indexes on short_code, user_id, created_at
- **Connection Pooling**: Async connection management
- **Async/Await**: Non-blocking I/O operations
- **Rate Limiting**: Prevent abuse and DDoS

### Monitoring & Logging
- **Structured Logging**: Request/response logging
- **Error Tracking**: Exception middleware
- **Metrics**: Response times, error rates
- **Health Checks**: Service dependency monitoring

---

## API Endpoints Overview

### URL Management
| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/v1/urls` | Create short URL |
| GET | `/api/v1/urls/{short_code}` | Get URL details |
| PUT | `/api/v1/urls/{short_code}` | Update URL |
| DELETE | `/api/v1/urls/{short_code}` | Delete URL |
| GET | `/api/v1/urls/{short_code}/redirect` | Redirect to original |

### Analytics
| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/v1/analytics/{short_code}` | Get click statistics |
| GET | `/api/v1/analytics/user/{user_id}` | Get user analytics |

### Admin
| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/v1/admin/health` | System health check |
| GET | `/api/v1/admin/stats` | Overall statistics |

---

## Development Workflow

```
Developer                Docker Compose           Services
   │                          │                       │
   ├─ Code changes ──────────►│                       │
   │                          ├──► Rebuild image      │
   │                          │                       │
   │                          ├──► Restart container ●
   │                          │                       │
   ├─ Run tests ─────────────►│ pytest                │
   │                          │                       │
   ├─ API request ───────────►├──────────────────────►│
   │                          │  FastAPI + Services   │
   │                          │  ↓ Database/Cache ───►│
   │                          │                       │
   │◄──────── Response ────────┤◄──────────────────────┤
   │                          │                       │
```

---

## File Structure Summary

```
url-shortener/
├── src/                          # Application code
│   ├── api/v1/endpoints/        # API routes
│   ├── core/                    # Core utilities
│   ├── db/                      # Database layer
│   │   ├── models/             # ORM models
│   │   ├── schemas/            # Pydantic schemas
│   │   └── repositories/       # Data access
│   ├── services/               # Business logic
│   ├── middleware/             # Custom middleware
│   ├── exceptions/             # Custom exceptions
│   ├── workers/                # Background tasks
│   └── main.py                # App entry point
│
├── tests/                       # Test suites
│   ├── unit/                   # Unit tests
│   └── integration/            # Integration tests
│
├── docker/                     # Container config
│   ├── Dockerfile             # Production
│   ├── Dockerfile.dev         # Development
│   └── nginx/                 # Web server config
│
├── kubernetes/                # K8s manifests
├── docs/                      # Documentation
├── docker-compose.yml         # Dev orchestration
└── requirements.txt           # Python deps
```

---

## Next Steps for Enhancement

1. **Authentication & Authorization**
   - OAuth2 integration
   - Role-based access control (RBAC)

2. **Advanced Analytics**
   - Geographic tracking
   - Device/browser detection
   - Custom reports

3. **API Features**
   - Bulk URL creation
   - URL expiration management
   - Custom domain support

4. **Monitoring**
   - Prometheus metrics
   - ELK stack integration
   - Distributed tracing

5. **Infrastructure**
   - Kubernetes deployment manifests
   - CI/CD pipeline (GitHub Actions)
   - Database backups and replication

