# URL Shortener Microservice Architecture

## System Design

This is a modern microservice architecture designed for scalability, reliability, and maintainability.

### Components

#### API Layer (FastAPI)
- RESTful API endpoints
- Request validation with Pydantic
- OpenAPI documentation
- Middleware for logging, CORS, rate limiting
- Exception handling and error responses

#### Business Logic (Services)
- URL shortening algorithm
- Analytics calculation
- Caching strategy
- Event publishing

#### Data Layer
- **PostgreSQL**: Primary data store for URLs and analytics
- **Cache**: Redis for hot data and session storage
- **ORM**: SQLAlchemy for type-safe database access
- **Repositories**: Data access pattern abstraction
- **Migrations**: Alembic for schema versioning

#### Message Queue (Kafka)
- Event streaming for analytics
- Decoupled communication
- Consumer groups for workers
- Topics: url.created, url.deleted, url.accessed

#### Background Workers
- Cleanup tasks (expired URLs)
- Analytics processing
- Event consumption

### Data Flow

```
Client Request
    ↓
Nginx (Load Balancing, SSL/TLS, Caching)
    ↓
FastAPI (Request Handling, Validation)
    ↓
Redis (Check Cache)
    ↓
PostgreSQL (Read/Write Data)
    ↓
Redis (Update Cache)
    ↓
Kafka (Publish Events)
    ↓
Worker (Process Events)
```

### Scaling Strategy

#### Horizontal Scaling
- Multiple API instances behind Nginx/Load Balancer
- Kubernetes for orchestration
- Auto-scaling based on CPU/Memory metrics

#### Vertical Scaling
- Database connection pooling
- Redis connection pooling
- Uvicorn worker threads

#### Optimization
- Caching frequently accessed URLs
- Database indexing on short_code and user_id
- Query optimization and pagination
- Kafka batch processing

### Database Schema

#### urls table
- id (UUID)
- short_code (unique, indexed)
- original_url (text)
- click_count
- created_at, updated_at, expires_at
- user_id, organization_id
- tags (JSON)

#### url_analytics table
- id (UUID)
- url_id (foreign key, indexed)
- user_agent, referer, ip_address
- country, city
- accessed_at (indexed)

#### audit_logs table
- id (UUID)
- action, entity_type, entity_id
- user_id
- old_values, new_values (JSON)
- timestamp (indexed)

### Security Measures

1. **Authentication**: JWT tokens for API access
2. **Authorization**: Role-based access control
3. **Validation**: Input validation with Pydantic
4. **Encryption**: HTTPS/TLS for data in transit
5. **SQL Injection Protection**: SQLAlchemy parameterized queries
6. **Rate Limiting**: Configurable request rate limits
7. **CORS**: Controlled cross-origin requests
8. **Headers**: Security headers (X-Frame-Options, X-Content-Type-Options)
9. **Logging**: Audit trails for sensitive operations

### Monitoring & Observability

1. **Application Metrics**: Prometheus-compatible endpoints
2. **Logging**: Structured logging with JSON format
3. **Health Checks**: Liveness and readiness probes
4. **Distributed Tracing**: Ready to integrate with Jaeger/Zipkin
5. **Error Tracking**: Exception monitoring

### Deployment Targets

#### Development
- Docker Compose with all services
- Hot reload for development
- Mock Kafka/Redis available

#### Staging
- Kubernetes cluster
- Separate databases
- Real services

#### Production
- Kubernetes (3+ replicas)
- Managed databases (AWS RDS, Azure Database)
- Managed cache (AWS ElastiCache, Azure Cache)
- CDN for static content
- Monitoring and alerting

### Performance Targets

- API Response Time: < 100ms (p95)
- Database Query Time: < 10ms (p95)
- Cache Hit Rate: > 80%
- Availability: 99.99%
- RPS Capacity: > 10,000 requests/second
