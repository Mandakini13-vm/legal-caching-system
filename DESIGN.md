\# Legal Case Management System — Caching Layer Design



\## 1. Project Overview



This project implements an in-memory caching layer for a Legal Case Management API using Python, FastAPI, and SQLite.



The main objective is to reduce repeated database queries and improve API response time.



\## 2. Architecture



The application follows this flow:



Client → FastAPI API → CaseCache → SQLite Database



\- Client sends a request to the API.

\- CaseCache checks whether the requested case exists in memory.

\- If found and not expired, cached data is returned.

\- If not found, data is fetched from SQLite.

\- The fetched result is stored in the cache.



\## 3. Caching Strategy



The system uses an in-memory cache.



\- Cache key: Case ID

\- Cache value: Case record

\- Expiration time (TTL): 60 seconds

\- Cache enabled/disabled using the CACHE\_ENABLED environment variable.

\- Cache hits and misses are tracked.



\## 4. Cache Invalidation



When a case is updated:



1\. The database record is updated.

2\. The corresponding cache entry is removed.

3\. The next GET request fetches fresh data from the database.

4\. The fresh record is stored in the cache.



This prevents outdated case information from being returned after an update.



\## 5. Performance Testing



Performance testing was performed using Grafana k6.



Test configuration:

\- Virtual users: 5

\- Duration: 20 seconds

\- Total requests: 100



\### Measured Results



| Metric | Cache OFF | Cache ON |

|---|---:|---:|

| Average response time | 18.12 ms | 11.86 ms |

| P95 response time | 29.05 ms | 18.35 ms |

| Failed requests | 0% | 0% |

| Total requests | 100 | 100 |



Average response time improved by approximately 34.6% in this local test.



Cache verification:

\- Hits: 99

\- Misses: 1

\- Entries: 1

\- Hit ratio: 99%



\## 6. Limitations



\- The cache is stored in application memory.

\- Cache entries are lost when the application restarts.

\- Multiple application instances do not share the same cache.

\- TTL expiration can cause a database query when an entry expires.



\## 7. Conclusion



The caching layer reduces repeated database access and improves measured response times in the local load test. Cache invalidation ensures that updated case information is fetched again instead of returning stale cached data.

