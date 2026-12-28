# Server Crash Analysis

## 1. Introduction

The Library Inventory and Management System uses FastAPI, PostgreSQL and Redis. A server crash during request processing can interrupt an operation and potentially leave the system in an inconsistent state if the operation is not handled correctly.

The impact depends on which component fails and at what stage the request is being processed.

## 2. Possible Crash Scenarios

### A. Crash During a Database Transaction

Consider a user borrowing a book.

The application must:
1. Identify an available book copy.
2. Mark the copy as Borrowed.
3. Create a borrowing record.
4. Commit the transaction.

If the application crashes before the transaction is committed, PostgreSQL rolls back the uncommitted transaction when the database connection closes. This prevents partially completed database changes.

If the transaction was already committed but the server crashed before sending the response, the operation may have succeeded even though the client received no response. A retry could potentially create duplicate operations unless idempotency is implemented.

### B. Crash During Redis Rate-Limit Processing

The Token Bucket operation is executed through a Redis Lua script.

Redis executes the script atomically, meaning another request cannot observe a partially executed script.

If the API server crashes after Redis consumes a token but before returning the HTTP response, the token remains consumed. The client may retry, resulting in another token being consumed.

This can cause a request to be rejected even though the original request did not receive a response.

### C. Redis Server Failure

If Redis becomes unavailable, the application returns HTTP 503 Service Unavailable.

The application follows a fail-closed approach instead of allowing requests without rate-limit checks. This prevents rate limits from being bypassed during Redis failure.

### D. PostgreSQL Server Failure

If PostgreSQL becomes unavailable, database-dependent operations fail. The API should return an appropriate service error rather than report an operation as successful.

## 3. Existing Reliability Measures

The application already includes:

- PostgreSQL transactions for borrowing and returning operations.
- Redis Lua scripts for atomic Token Bucket execution.
- Shared Redis storage across multiple API instances.
- Database connection cleanup using dependency lifecycle management.
- Redis connection timeouts.
- Fail-closed rate limiting when Redis is unavailable.
- Docker Compose health checks for PostgreSQL and Redis.

## 4. Improvements With More Development Time

The following improvements would strengthen production reliability:

1. **Idempotency keys:** Prevent duplicate operations when clients retry requests after an uncertain response.
2. **Retry mechanisms:** Introduce controlled retries for temporary database and Redis failures, with appropriate safeguards.
3. **Redis persistence:** Configure Redis AOF or suitable persistence policies to reduce state loss after Redis restarts.
4. **Monitoring and logging:** Add structured logs, health monitoring and alerting for failures.
5. **Database recovery:** Improve backup, recovery and transaction monitoring procedures.
6. **Background task management:** Use durable task queues for operations that must survive application restarts.

## 5. Conclusion

The application uses PostgreSQL transactions and Redis atomic scripts to reduce the risk of inconsistent operations during failures. The two API instances also share Redis state, ensuring that rate-limit decisions remain consistent across instances.

Further improvements such as idempotency, monitoring, persistence and durable background processing would make the application more reliable and suitable for production deployment.