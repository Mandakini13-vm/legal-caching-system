Legal Case Management System — Caching Layer Design



1\. Project Overview



This project implements an in-memory caching layer for a Legal Case Management API using Python, FastAPI, and SQLite.



The objective is to reduce repeated database queries, improve API response time, and prevent outdated data from being returned after case updates.



2\. System Architecture



Architecture Diagram



flowchart TD

&#x20;   A\[Client] --> B\[FastAPI Application]

&#x20;   B --> C\[CaseCache]

&#x20;   C --> D{Cache Hit?}

&#x20;   D -->|Yes| E\[Return Cached Case]

&#x20;   D -->|No| F\[SQLite Database]

&#x20;   F --> G\[Store Result in Cache]

&#x20;   G --> H\[Return Case Data]

&#x20;   E --> I\[Client Response]

&#x20;   H --> I



Request Flow



The client sends a GET request to the FastAPI application.



The application checks the CaseCache using the case ID.



If valid cached data exists, it is returned immediately.



If no valid cache entry exists, SQLite is queried.



The database result is stored in the cache.



The application returns the case information to the client.



3\. Caching Strategy



The system uses an in-memory cache.



Cache type: In-memory dictionary



Cache key: Case ID



Cache value: Case record



Expiration time (TTL): 60 seconds



Cache configuration: CACHE\_ENABLED environment variable



Thread synchronization: Python Lock



Statistics: Cache hits, misses, and entries



4\. Cache Invalidation Strategy



Manual cache invalidation is used when a case is updated.



Update Flow



The application receives a PUT request.



The SQLite database record is updated.



The corresponding cache entry is removed.



The next GET request retrieves fresh data from SQLite.



The fresh result is stored in the cache.



This approach prevents outdated cached case information from being returned after an update.



5\. Performance Testing



Performance testing was performed using Grafana k6.



Test Configuration



Virtual users: 5



Duration: 20 seconds



Total requests: 100



Endpoint: GET /cases/1



Measured Results



Metric



Cache OFF



Cache ON



Average response time



18.12 ms



11.86 ms



Minimum response time



2.73 ms



2.78 ms



Maximum response time



175.86 ms



111.05 ms



P95 response time



29.05 ms



18.35 ms



Failed requests



0%



0%



Total requests



100



100



Average response time improvement:



Approximately 34.6% in the local test.



Cache Statistics



Cache hits: 99



Cache misses: 1



Cache entries: 1



Cache hit ratio: 99%



These measurements represent a local test environment and are not a production performance guarantee.



6\. Design Trade-offs



Advantages



Faster repeated reads through cached results.



Fewer repeated database queries.



Simple implementation using Python.



No external caching service required.



Cache invalidation after updates prevents stale results.



Limitations and Trade-offs



In-memory cache is lost when the application restarts.



Separate application instances do not share cache entries.



A cache miss requires a database query.



TTL expiration may cause additional database reads.



The Python Lock protects shared cache operations within one application process but does not provide distributed synchronization.



Alternative



Redis could be used in a future version to provide shared caching across multiple application instances.



7\. Testing and Validation



The following tests and checks were performed:



Retrieved a case from SQLite.



Retrieved the same case again to verify a cache hit.



Updated the case.



Retrieved the case again to verify updated information.



Ran automated tests using pytest.



Performed load testing with Grafana k6.



Verified cache hit and miss statistics.



Automated test command:



pytest -v



Load test command:



k6 run loadtest.js



8\. Limitations



The current implementation uses in-memory caching.



Cache data does not survive application restarts.



Only update-based invalidation is implemented.



The current load test uses a single case endpoint and a local environment.



9\. Conclusion



The caching layer reduces repeated database access and improves measured API response times in the local load test.



The implementation uses TTL-based expiration and manual invalidation after updates to maintain cache consistency.



The design is suitable as a basic caching implementation and can be extended using distributed caching solutions such as Redis.

