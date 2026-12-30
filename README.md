Legal Case Management System

A Python FastAPI application with an in-memory caching layer to improve API response times and reduce repeated database queries.

Features

FastAPI REST API

SQLite database

In-memory case caching

60-second cache TTL

Cache enable/disable using environment variable

Cache hit and miss statistics

Cache invalidation after case updates

Automated tests using pytest

Continuous Integration using GitHub Actions

Technology Stack

Python

FastAPI

SQLite

Pytest

Grafana k6

GitHub Actions

Installation

Clone the repository:

git clone https://github.com/Mandakini13-vm/legal-caching-system.git
cd legal-caching-system

Create a virtual environment:

python -m venv .venv

Activate it on Windows:

.\.venv\Scripts\Activate.ps1

Install dependencies:

pip install -r requirements.txt

Install Grafana k6 separately by following its official installation guide:
https://grafana.com/docs/k6/latest/set-up/install-k6/

Run the Application

Start the FastAPI server:

uvicorn main:app --reload --port 8002

Keep the server running.

Open these URLs:

API: http://127.0.0.1:8002/

API documentation: http://127.0.0.1:8002/docs

Cache statistics: http://127.0.0.1:8002/cache/stats

API Endpoints

Method

Endpoint

Description

GET

/

API home

GET

/cases/{case_id}

Retrieve a case

PUT

/cases/{case_id}

Update a case

GET

/cache/stats

View cache statistics

POST

/auth/signup

Create an account

Cache Configuration

Caching is enabled by default.

To enable caching in PowerShell:

$env:CACHE_ENABLED="1"

To disable caching:

$env:CACHE_ENABLED="0"

Restart the application after changing the environment variable.

Cache Invalidation

When a case is updated:

The database record is updated.

Its corresponding cache entry is removed.

The next GET request retrieves fresh data.

The fresh result is stored in the cache.

See CACHE_INVALIDATION.md.

Testing

Run automated tests:

pytest -v

Expected result: 3 tests passed.

Load Testing

First, start the FastAPI server in PowerShell Terminal 1:

uvicorn main:app --reload --port 8002

Keep the server running.

Open a second PowerShell terminal and navigate to the project directory.

Activate the virtual environment:

.\.venv\Scripts\Activate.ps1

Run the k6 load test:

k6 run loadtest.js

Make sure the FastAPI server is running before starting the load test.

Performance Test Results

Test configuration:

Virtual users: 5

Duration: 20 seconds

Requests: 100

Metric

Cache OFF

Cache ON

Average response time

18.12 ms

11.86 ms

P95 response time

29.05 ms

18.35 ms

Failed requests

0%

0%

Measured average response time improvement: approximately 34.6%.

Cache verification:

Hits: 99

Misses: 1

Hit ratio: 99%

These are results from a local test, not a production performance guarantee.

Continuous Integration

GitHub Actions automatically runs the pytest test suite on pushes and pull requests to the main branch.

Project Documentation

Design Document

Cache Invalidation

Repository

https://github.com/Mandakini13-vm/legal-caching-system