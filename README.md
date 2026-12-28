## Project Scope

This project currently focuses exclusively on backend development. It provides RESTful APIs for library management, authentication, role-based access control, and Redis-based rate limiting.

**Note:** A frontend interface has not been developed. All API functionalities can be accessed and tested through FastAPI's Swagger UI at `/docs`.




# Library Inventory & Management System

A backend application built using **FastAPI, PostgreSQL, Redis and Docker**. It provides library inventory management, user authentication, role-based access control, book borrowing and returning, and a distributed API rate limiter using the Token Bucket algorithm.

## 1. Features

- User registration and JWT-based authentication.
- Role-Based Access Control (RBAC):
  - Admin
  - Librarian
  - Student
- Book creation, updating, deletion and listing.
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

### Application Layers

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

### Default Configuration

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

### Failure Handling

If Redis becomes unavailable, the application returns HTTP 503 instead of bypassing rate limiting.

This is a **fail-closed** approach that prevents requests from exceeding the configured limit during a Redis outage.

## 6. Running the Application with Docker

### Prerequisites

- Git
- Docker Engine
- Docker Compose

### Step 1: Clone the Repository

```bash
git clone https://github.com/SwayamNN/Library-Inventory-API-Rate-Limiter.git

cd Library-Inventory-API-Rate-Limiter
```

### Step 2: Configure Environment Variables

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

Use the same PostgreSQL credentials consistently. Use a strong random JWT secret. Do not commit `.env` to GitHub.

### Step 3: Build the Containers

```bash
docker compose build
```

### Step 4: Start the Application

```bash
docker compose up -d
```

This starts:

- API instance 1 on port 8000
- API instance 2 on port 8001
- PostgreSQL
- Redis
- Database migration service

### Step 5: Verify Containers

```bash
docker compose ps
```

### Step 6: Access Swagger Documentation

- API Instance 1: http://localhost:8000/docs
- API Instance 2: http://localhost:8001/docs

Register a user through the API before accessing protected endpoints. Public registration assigns the Student role. Admin and Librarian roles must be provisioned separately.

### Stop the Application

```bash
docker compose down
```

PostgreSQL data is retained in the named Docker volume.

To remove the database volume as well:

```bash
docker compose down -v
```

**Warning:** This permanently deletes the persisted PostgreSQL data.

## 7. Running Automated Tests

Run the tests after starting the Docker Compose services.

### Test 1: Token Bucket Concurrency

This test sends 100 concurrent requests with a bucket capacity of 20 and no refill during the test.

Expected result:

- 20 accepted requests
- 80 rejected requests

Run:

```bash
docker compose exec api1 pytest -q tests/test_rate_limiter.py
```

### Test 2: Rate Limiting Across Two API Instances

Register a user through the API documentation:

- http://localhost:8000/docs

Set the credentials of the registered account in your terminal:

```bash
read -r -p "Email: " TEST_EMAIL
read -r -s -p "Password: " TEST_PASSWORD
echo
```

Run the integration test inside the API container:

```bash
docker compose exec \
  -e TEST_EMAIL="$TEST_EMAIL" \
  -e TEST_PASSWORD="$TEST_PASSWORD" \
  api1 python -m pytest -v tests/test_two_instances.py
```

Clear the credentials from the current shell:

```bash
unset TEST_EMAIL TEST_PASSWORD
```

The test sends 100 concurrent requests across two API instances.

Expected result:

- 20 successful requests.
- 80 HTTP 429 responses.
- `Retry-After` header present in rejected responses.

Both API instances and Redis must be running.
## 8. Repository Structure

```text
Library-Inventory-API-Rate-Limiter/
│
├── app/
│   ├── core/
│   ├── crud/
│   ├── database/
│   ├── models/
│   ├── rate_limiter/
│   ├── routers/
│   ├── schemas/
│   └── services/
│
├── migrations/
│   └── versions/
│
├── tests/
│   ├── test_rate_limiter.py
│   └── test_two_instances.py
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── alembic.ini
├── README.md
├── CRASH_ANALYSIS.md
├── .dockerignore
└── .gitignore
```

## 9. Failure Analysis

Refer to [CRASH_ANALYSIS.md](CRASH_ANALYSIS.md) for the discussion of:

- Server crashes during request processing.
- Database transaction behaviour.
- Redis rate-limit processing.
- Failure handling and recovery.
- Possible reliability improvements.