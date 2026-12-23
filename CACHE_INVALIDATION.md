\# Cache Invalidation Documentation



\## 1. Purpose



Cache invalidation ensures that outdated case information is not returned after a database update.



\## 2. Invalidation Method



This project uses manual cache invalidation.



Whenever a case is updated through the PUT `/cases/{case\_id}` endpoint:



1\. The application updates the database record.

2\. The application removes the corresponding case from the cache.

3\. The next GET request reads the latest record from SQLite.

4\. The new record is stored in the cache.



\## 3. Example



Suppose case ID 1 has the following cached data:



\- Title: Sample Contract Dispute

\- Status: Pending



After updating the case status to Resolved:



\- The old cache entry is removed.

\- The next GET request retrieves the updated record.

\- The cache stores the new record.



\## 4. Testing



Cache invalidation was verified using these steps:



1\. Fetch a case to populate the cache.

2\. Fetch it again and verify a cache hit.

3\. Update the case using the PUT endpoint.

4\. Fetch the case again.

5\. Confirm that the latest database values are returned.



Observed cache statistics after load testing:



\- Cache hits: 99

\- Cache misses: 1

\- Cache entries: 1



\## 5. Conclusion



Manual invalidation keeps cached case records consistent after updates. The 60-second TTL also removes expired entries when they are accessed again.

