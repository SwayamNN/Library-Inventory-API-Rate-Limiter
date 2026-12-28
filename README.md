# Library Inventory & Management System

A backend application built using **FastAPI, PostgreSQL, Redis and Docker**. It provides library inventory management, user authentication, role-based access control, book borrowing and returning, and a distributed API rate limiter using the Token Bucket algorithm.

## 1. Features

- User registration and JWT-based authentication.
- Role-Based Access Control (RBAC):
  - Admin
  - Librarian
  - Student
- Book creation, updating, deletion and searching.
- Management of multiple physical copies of books.
- Book borrowing and returning.
- Borrowing history and record management.
- Redis-based Token Bucket API rate limiter.
- Shared rate-limiting state across multiple API instances.
- HTTP 429 responses with `Retry-After` headers.
- Fail-closed behaviour when Redis is unavailable.
- Docker-based deployment with PostgreSQL and Redis.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API framework |
| PostgreSQL | Persistent relational database |
| SQLAlchemy | ORM and database operations |
| Alembic | Database migrations |
| Redis | Rate-limiting state |
| JWT | Authentication |
| Pytest | Automated testing |
| HTTPX | HTTP API testing |
| Docker | Containerization |
| Docker Compose | Multi-container deployment |

## 3. Architecture

The application follows a layered architecture:

```text
                Client
                  |
                  v
              FastAPI
                  |
                Router
                  |
                Service
                  |
                 CRUD
                  |
          +-------+-------+
          |               |
          v               v
      PostgreSQL        Redis
      Persistent      Rate Limiter
      Data             State
```

### Application layers

- **Routers:** Handle HTTP requests, authentication dependencies and response codes.
- **Services:** Implement business logic and application rules.
- **CRUD:** Perform database operations.
- **Models:** Define database tables using SQLAlchemy.
- **Schemas:** Validate request and response data using Pydantic.
- **Core:** Contains configuration, security and dependencies.
- **Rate Limiter:** Implements the Redis-based Token Bucket algorithm.

## 4. Database Design

The application uses PostgreSQL with the following tables:

| Table | Purpose |
|---|---|
| users | Stores user information and password hashes |
| roles | Stores available roles |
| user_roles | Maps users to roles |
| books | Stores book details |
| book_copies | Tracks individual physical copies |
| borrow_records | Stores borrowing and return history |

Passwords are hashed before being stored. Public registration automatically assigns the Student role. Administrative roles are assigned through controlled provisioning.

## 5. API Rate Limiting

The application implements the **Token Bucket algorithm** using Redis.

### Default configuration

| Parameter | Value |
|---|---:|
| Bucket capacity | 20 tokens |
| Refill rate | 1 token every 3 seconds |
| Token consumption | 1 token per request |
| Storage | Redis |

### Working

1. Each authenticated user has an independent token bucket.
2. Every accepted request consumes one token.
3. Tokens refill gradually over time.
4. If the bucket has no available tokens, the request is rejected.
5. Rejected requests receive HTTP 429 and a `Retry-After` header.

Redis executes the bucket operation using an atomic Lua script. This prevents concurrent API instances from independently consuming the same token.

### Failure handling

If Redis becomes unavailable, the application returns HTTP 503 instead of bypassing rate limiting.

This is a fail-closed approach that prevents requests from exceeding the configured limit during a Redis outage.

## 6. Running the Application with Docker

### Prerequisites

- Docker
- Docker Compose
- Git

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Library_inventory_API_rate_limiter
```

### Step 2: Configure environment variables

Create a `.env` file in the project root:

```env
POSTGRES_USER=library_user
POSTGRES_PASSWORD=YOUR_SECURE_PASSWORD
POSTGRES_DB=library_db

DATABASE_URL=postgresql+psycopg://library_user:YOUR_SECURE_PASSWORD@localhost:5432/library_db

REDIS_URL=redis://localhost:6379/0

JWT_SECRET_KEY=YOUR_LONG_RANDOM_SECRET
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Use the same PostgreSQL credentials consistently. Do not commit `.env` to GitHub.

### Step 3: Build the containers

```bash
docker compose build
```

### Step 4: Start the application

```bash
docker compose up -d
```

This starts:

- API instance 1 on port 8000
- API instance 2 on port 8001
- PostgreSQL
- Redis
- Database migration service

### Step 5: Verify containers

```bash
docker compose ps
```

### Step 6: Access Swagger documentation

- API Instance 1: http://localhost:8000/docs
- API Instance 2: http://localhost:8001/docs

### Stop the application

```bash
docker compose down
```

PostgreSQL data is retained in the named Docker volume.

## 7. Running Automated Tests

Install dependencies:

