[1mdiff --git a/README.md b/README.md[m
[1mindex dff56be..ef4c085 100644[m
[1m--- a/README.md[m
[1m+++ b/README.md[m
[36m@@ -9,7 +9,7 @@[m [mA backend application built using **FastAPI, PostgreSQL, Redis and Docker**. It[m
   - Admin[m
   - Librarian[m
   - Student[m
[31m-- Book creation, updating, deletion and searching.[m
[32m+[m[32m- Book creation, updating, deletion and listing.[m
 - Management of multiple physical copies of books.[m
 - Book borrowing and returning.[m
 - Borrowing history and record management.[m
[36m@@ -59,7 +59,7 @@[m [mThe application follows a layered architecture:[m
       Data             State[m
 ```[m
 [m
[31m-### Application layers[m
[32m+[m[32m### Application Layers[m
 [m
 - **Routers:** Handle HTTP requests, authentication dependencies and response codes.[m
 - **Services:** Implement business logic and application rules.[m
[36m@@ -88,7 +88,7 @@[m [mPasswords are hashed before being stored. Public registration automatically assi[m
 [m
 The application implements the **Token Bucket algorithm** using Redis.[m
 [m
[31m-### Default configuration[m
[32m+[m[32m### Default Configuration[m
 [m
 | Parameter | Value |[m
 |---|---:|[m
[36m@@ -107,28 +107,29 @@[m [mThe application implements the **Token Bucket algorithm** using Redis.[m
 [m
 Redis executes the bucket operation using an atomic Lua script. This prevents concurrent API instances from independently consuming the same token.[m
 [m
[31m-### Failure handling[m
[32m+[m[32m### Failure Handling[m
 [m
 If Redis becomes unavailable, the application returns HTTP 503 instead of bypassing rate limiting.[m
 [m
[31m-This is a fail-closed approach that prevents requests from exceeding the configured limit during a Redis outage.[m
[32m+[m[32mThis is a **fail-closed** approach that prevents requests from exceeding the configured limit during a Redis outage.[m
 [m
 ## 6. Running the Application with Docker[m
 [m
 ### Prerequisites[m
 [m
[31m-- Docker[m
[31m-- Docker Compose[m
 - Git[m
[32m+[m[32m- Docker Engine[m
[32m+[m[32m- Docker Compose[m
 [m
[31m-### Step 1: Clone the repository[m
[32m+[m[32m### Step 1: Clone the Repository[m
 [m
 ```bash[m
[31m-git clone YOUR_GITHUB_REPOSITORY_URL[m
[31m-cd Library_inventory_API_rate_limiter[m
[32m+[m[32mgit clone https://github.com/SwayamNN/Library-Inventory-API-Rate-Limiter.git[m
[32m+[m
[32m+[m[32mcd Library-Inventory-API-Rate-Limiter[m
 ```[m
 [m
[31m-### Step 2: Configure environment variables[m
[32m+[m[32m### Step 2: Configure Environment Variables[m
 [m
 Create a `.env` file in the project root:[m
 [m
[36m@@ -146,15 +147,15 @@[m [mJWT_ALGORITHM=HS256[m
 ACCESS_TOKEN_EXPIRE_MINUTES=30[m
 ```[m
 [m
[31m-Use the same PostgreSQL credentials consistently. Do not commit `.env` to GitHub.[m
[32m+[m[32mUse the same PostgreSQL credentials consistently. Use a strong random JWT secret. Do not commit `.env` to GitHub.[m
 [m
[31m-### Step 3: Build the containers[m
[32m+[m[32m### Step 3: Build the Containers[m
 [m
 ```bash[m
 docker compose build[m
 ```[m
 [m
[31m-### Step 4: Start the application[m
[32m+[m[32m### Step 4: Start the Application[m
 [m
 ```bash[m
 docker compose up -d[m
[36m@@ -168,18 +169,20 @@[m [mThis starts:[m
 - Redis[m
 - Database migration service[m
 [m
[31m-### Step 5: Verify containers[m
[32m+[m[32m### Step 5: Verify Containers[m
 [m
 ```bash[m
 docker compose ps[m
 ```[m
 [m
[31m-### Step 6: Access Swagger documentation[m
[32m+[m[32m### Step 6: Access Swagger Documentation[m
 [m
 - API Instance 1: http://localhost:8000/docs[m
 - API Instance 2: http://localhost:8001/docs[m
 [m
[31m-### Stop the application[m
[32m+[m[32mRegister a user through the API before accessing protected endpoints. Public registration assigns the Student role. Admin and Librarian roles must be provisioned separately.[m
[32m+[m
[32m+[m[32m### Stop the Application[m
 [m
 ```bash[m
 docker compose down[m
[36m@@ -187,7 +190,100 @@[m [mdocker compose down[m
 [m
 PostgreSQL data is retained in the named Docker volume.[m
 [m
[32m+[m[32mTo remove the database volume as well:[m
[32m+[m
[32m+[m[32m```bash[m
[32m+[m[32mdocker compose down -v[m
[32m+[m[32m```[m
[32m+[m
[32m+[m[32m**Warning:** This permanently deletes the persisted PostgreSQL data.[m
[32m+[m
 ## 7. Running Automated Tests[m
 [m
[31m-Install dependencies:[m
[32m+[m[32mRun the tests after starting the Docker Compose services.[m
[32m+[m
[32m+[m[32m### Test 1: Token Bucket Concurrency[m
[32m+[m
[32m+[m[32mThis test sends 100 concurrent requests with a bucket capacity of 20 and no refill during the test.[m
[32m+[m
[32m+[m[32mExpected result:[m
[32m+[m
[32m+[m[32m- 20 accepted requests[m
[32m+[m[32m- 80 rejected requests[m
[32m+[m
[32m+[m[32mRun:[m
[32m+[m
[32m+[m[32m```bash[m
[32m+[m[32mdocker compose exec api1 pytest -q tests/test_rate_limiter.py[m
[32m+[m[32m```[m
[32m+[m
[32m+[m[32m### Test 2: Rate Limiting Across Two API Instances[m
[32m+[m
[32m+[m[32mFirst, register a user through:[m
[32m+[m
[32m+[m[32mhttp://localhost:8000/docs[m
[32m+[m
[32m+[m[32mSet the credentials for that registered account in your terminal:[m
[32m+[m
[32m+[m[32m```bash[m
[32m+[m[32mexport TEST_EMAIL="your_registered_email"[m
[32m+[m[32mexport TEST_PASSWORD="your_registered_password"[m
[32m+[m[32m```[m
[32m+[m
[32m+[m[32mRun the integration test:[m
[32m+[m
[32m+[m[32m```bash[m
[32m+[m[32mpytest -q tests/test_two_instances.py[m
[32m+[m[32m```[m
[32m+[m
[32m+[m[32mThe test sends 100 concurrent requests across API instances running on ports 8000 and 8001.[m
[32m+[m
[32m+[m[32mExpected result:[m
[32m+[m
[32m+[m[32m- 20 successful requests[m
[32m+[m[32m- 80 HTTP 429 responses[m
[32m+[m[32m- `Retry-After` header present in rejected responses[m
[32m+[m
[32m+[m[32mBoth API instances and the Docker Redis service must be running.[m
[32m+[m
[32m+[m[32m## 8. Repository Structure[m
[32m+[m
[32m+[m[32m```text[m
[32m+[m[32mLibrary-Inventory-API-Rate-Limiter/[m
[32m+[m[32m│[m
[32m+[m[32m├── app/[m
[32m+[m[32m│   ├── core/[m
[32m+[m[32m│   ├── crud/[m
[32m+[m[32m│   ├── database/[m
[32m+[m[32m│   ├── models/[m
[32m+[m[32m│   ├── rate_limiter/[m
[32m+[m[32m│   ├── routers/[m
[32m+[m[32m│   ├── schemas/[m
[32m+[m[32m│   └── services/[m
[32m+[m[32m│[m
[32m+[m[32m├── migrations/[m
[32m+[m[32m│   └── versions/[m
[32m+[m[32m│[m
[32m+[m[32m├── tests/[m
[32m+[m[32m│   ├── test_rate_limiter.py[m
[32m+[m[32m│   └── test_two_instances.py[m
[32m+[m[32m│[m
[32m+[m[32m├── Dockerfile[m
[32m+[m[32m├── docker-compose.yml[m
[32m+[m[32m├── requirements.txt[m
[32m+[m[32m├── alembic.ini[m
[32m+[m[32m├── README.md[m
[32m+[m[32m├── CRASH_ANALYSIS.md[m
[32m+[m[32m├── .dockerignore[m
[32m+[m[32m└── .gitignore[m
[32m+[m[32m```[m
[32m+[m
[32m+[m[32m## 9. Failure Analysis[m
[32m+[m
[32m+[m[32mRefer to [CRASH_ANALYSIS.md](CRASH_ANALYSIS.md) for the discussion of:[m
 [m
[32m+[m[32m- Server crashes during request processing.[m
[32m+[m[32m- Database transaction behaviour.[m
[32m+[m[32m- Redis rate-limit processing.[m
[32m+[m[32m- Failure handling and recovery.[m
[32m+[m[32m- Possible reliability improvements.[m
\ No newline at end of file[m
