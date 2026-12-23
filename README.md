\# Legal Case Management System



A Python FastAPI application with an in-memory caching layer to improve API response times and reduce repeated database queries.



\## Features



\- FastAPI REST API

\- SQLite database

\- In-memory case caching

\- 60-second cache TTL

\- Cache enable/disable using environment variable

\- Cache hit and miss statistics

\- Cache invalidation after case updates

\- Automated tests using pytest

\- Continuous Integration using GitHub Actions



\## Technology Stack



\- Python

\- FastAPI

\- SQLite

\- Pytest

\- Grafana k6

\- GitHub Actions



\## Installation



Clone the repository:



```bash

git clone https://github.com/Mandakini13-vm/legal-caching-system.git

cd legal-caching-system

```



Create a virtual environment:



```bash

python -m venv .venv

```



Activate it on Windows:



```powershell

.\\.venv\\Scripts\\Activate.ps1

```



Install dependencies:



```bash

pip install -r requirements.txt

```



\## Run the Application



```bash

uvicorn main:app --reload --port 8002

```



Open:



\- API: http://127.0.0.1:8002/

\- API documentation: http://127.0.0.1:8002/docs

\- Cache statistics: http://127.0.0.1:8002/cache/stats



\## API Endpoints



| Method | Endpoint | Description |

|---|---|---|

| GET | / | API home |

| GET | /cases/{case\_id} | Retrieve a case |

| PUT | /cases/{case\_id} | Update a case |

| GET | /cache/stats | View cache statistics |

| POST | /auth/signup | Create an account |



\## Cache Configuration



Caching is enabled by default.



To enable:



```powershell

$env:CACHE\_ENABLED="1"

```



To disable:



```powershell

$env:CACHE\_ENABLED="0"

```



Restart the application after changing the environment variable.



\## Cache Invalidation



When a case is updated:



1\. The database record is updated.

2\. Its corresponding cache entry is removed.

3\. The next GET request retrieves fresh data.

4\. The fresh result is stored in the cache.



See \[CACHE\_INVALIDATION.md](CACHE\_INVALIDATION.md).



\## Testing



Run automated tests:



```bash

pytest -v

```



Run the load test:



```bash

k6 run loadtest.js

```



\## Performance Test Results



Test configuration:

\- Virtual users: 5

\- Duration: 20 seconds

\- Requests: 100



| Metric | Cache OFF | Cache ON |

|---|---:|---:|

| Average response time | 18.12 ms | 11.86 ms |

| P95 response time | 29.05 ms | 18.35 ms |

| Failed requests | 0% | 0% |



Measured average response time improvement: approximately 34.6%.



Cache verification:

\- Hits: 99

\- Misses: 1

\- Hit ratio: 99%



These are results from a local test, not a production performance guarantee.



\## Continuous Integration



GitHub Actions automatically runs the pytest test suite on pushes and pull requests to the main branch.



\## Project Documentation



\- \[Design Document](DESIGN.md)

\- \[Cache Invalidation](CACHE\_INVALIDATION.md)



\## Repository



https://github.com/Mandakini13-vm/legal-caching-system



