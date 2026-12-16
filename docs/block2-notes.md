\# Block 2 — Data Storage



\## Step 1: Database Indexing



\### Objective



Understand database indexing by measuring query performance before and after creating an index on a table containing one million URL mappings.



\### Implementation



\- Inspected existing primary and unique indexes in the URL Shortener.

\- Created a separate indexing\_experiment table.

\- Generated one million records using SQL CROSS JOIN.

\- Executed EXPLAIN ANALYZE without a secondary index.

\- Created a B-tree index on short\_code.

\- Repeated the same query and compared performance.

\- Measured table and index storage requirements.



\### Experimental Results



| Metric | Result |

|---|---:|

| Dataset size | 1,000,000 rows |

| Insertion time | 4.25 seconds |

| Index creation time | 2.24 seconds |

| Before indexing | 150 ms |

| After indexing | 0.46 ms |

| Speedup | 326.09x |

| Execution time reduction | 99.69% |

| Table data storage | 71.61 MB |

| Secondary index storage | 27.56 MB |



\### Key Concepts



\- Full table scan: O(N) search complexity.

\- B+ tree index: Approximately O(log N) point lookup complexity.

\- Clustered index: Stores actual row data at leaf nodes.

\- Secondary index: Stores indexed values and primary keys in InnoDB.

\- EXPLAIN: Displays the estimated query execution plan.

\- EXPLAIN ANALYZE: Executes the query and reports actual execution statistics.

\- Space-time trade-off: Additional storage can significantly reduce execution time.

\- Read-write trade-off: Indexes accelerate suitable reads but introduce write overhead.



\### Technical Issue Encountered



MySQL returned ERROR 1137: Can't reopen table when referencing the same temporary table multiple times in a CROSS JOIN.



Resolved by replacing the temporary digits table with a regular helper table, which was removed after data generation.



\### Benchmark Limitations



\- One measured execution per configuration.

\- Repeated lookup of one specific short code.

\- Storage measurements are approximate.

\- Write performance overhead was not measured.



\### Conclusion



Database indexing significantly improved lookup performance. The indexed query achieved approximately 326x speedup while requiring an additional 27.56 MB of secondary index storage.



The original URL Shortener already uses a unique index on short\_url, making redirect lookups efficient.



\## Step 2: SQL vs NoSQL — MySQL vs Redis



\### Objective



Compare relational and in-memory key-value storage using an identical dataset of one million URL mappings.



\### Implementation



\- Added Redis to Docker Compose.

\- Enabled Redis AOF persistence.

\- Learned SET, GET, EXISTS and DEL commands.

\- Exported MySQL records using Redis Serialization Protocol (RESP).

\- Imported one million records using Redis pipelining.

\- Implemented sequential and concurrent Python benchmarks.

\- Validated every measured read against the expected URL.



\### Sequential Benchmark



| Metric | MySQL | Redis |

|---|---:|---:|

| Requests | 10,000 | 10,000 |

| Average latency | 3.5464 ms | 2.5936 ms |

| P95 latency | 8.7160 ms | 6.4122 ms |

| Throughput | 281.58 req/s | 384.87 req/s |

| Success rate | 100% | 100% |



Redis achieved 1.37x speedup and 26.87% lower average latency.



\### Concurrent Benchmark



| Workers | MySQL req/s | Redis req/s | Redis speedup |

|---:|---:|---:|---:|

| 1 | 396.24 | 555.80 | 1.40x |

| 5 | 2547.48 | 3480.35 | 1.37x |

| 10 | 2178.53 | 4368.21 | 2.01x |

| 25 | 2549.57 | 5015.05 | 1.97x |

| 50 | 2522.75 | 5216.12 | 2.07x |



\### Average Latency



| Workers | MySQL (ms) | Redis (ms) |

|---:|---:|---:|

| 1 | 2.5200 | 1.7961 |

| 5 | 1.9508 | 1.4249 |

| 10 | 4.5013 | 2.2466 |

| 25 | 9.6018 | 4.8736 |

| 50 | 18.7527 | 9.2800 |



\### Memory and Storage



\- MySQL allocated table and index storage: 99.17 MiB.

\- Redis allocated memory: 100.75 MiB.

\- Redis dataset memory: 53.69 MiB.

\- Redis resident memory: 110.14 MiB.



MySQL disk allocation and Redis RAM usage are different metrics and cannot be directly equated.



\### Key Findings



\- Redis outperformed MySQL at every tested concurrency level.

\- MySQL throughput largely saturated around 2,500 requests per second.

\- Redis achieved a peak observed throughput of 5,216.12 requests per second.

\- Redis achieved 2.07x higher throughput at 50 workers.

\- Increasing concurrency beyond saturation increased latency without significant throughput improvement.

\- All 100,000 measured concurrent benchmark requests returned correct results.



\### Concepts Learned



\- SQL vs NoSQL

\- In-memory storage

\- Redis Serialization Protocol

\- Redis pipelining

\- Persistence using AOF

\- Concurrent request processing

\- Persistent database connections

\- Connection pooling

\- Throughput saturation

\- Latency-throughput trade-off

\- Cache-aside architecture



\### Benchmark Limitations



\- Both databases ran on the same laptop using Docker.

\- Client and network overhead were included.

\- One measured run per concurrency configuration.

\- Only point-read operations were tested.

\- Sequential and concurrent scripts used different warm-up conditions.

\- CPU and network bottlenecks were not independently profiled.



\### Conclusion



Redis provides efficient key-value lookups, while MySQL provides relational and transactional capabilities. A hybrid architecture using MySQL as the source of truth and Redis as a cache is suitable for the URL Shortener.



Redis has been benchmarked independently but has not yet been integrated into the Spring Boot redirect service.



\## Step 3 — Database Replication



\### Objective



Implement MySQL primary-replica replication, demonstrate replication lag and eventual consistency, and evaluate read scalability.



\### Architecture



\- MySQL 8.4 primary: server ID 1, port 3307.

\- MySQL 8.4 replica: server ID 2, port 3308.

\- GTID-based asynchronous replication.

\- Binary logs and relay logs enabled.

\- Replica protected using read\_only and super\_read\_only.

\- Both instances run in Docker on the same physical laptop.



\### Replication verification



Successfully verified:



\- Automatic INSERT replication.

\- Automatic UPDATE replication.

\- Automatic DELETE replication.

\- Direct writes to the replica rejected.

\- Database account and permission replication.

\- One million indexed records available on both servers.



\### Replication lag experiment



1\. Paused the replica SQL applier thread.

2\. Inserted record 4 into the primary.

3\. Primary contained three records while replica contained two.

4\. Observed a stale read on the replica.

5\. Restarted the SQL applier thread.

6\. Replica applied the missing transaction.

7\. Both databases contained three records.



Final replication status:



\- Replica\_IO\_Running: Yes

\- Replica\_SQL\_Running: Yes

\- Seconds\_Behind\_Source: 0

\- Replication errors: 0



This demonstrated replication lag, stale reads and eventual consistency. The lag was artificially induced rather than measured under normal operation.



\### Read scalability benchmark



Script: benchmark\_replication.py



\- Dataset: 1,000,000 indexed URL mappings.

\- Requests per configuration: 10,000.

\- Concurrent workers: 2, 5, 10, 25, 50.

\- Persistent database connections.

\- Fixed random seed and identical query workload.

\- Dedicated read-only benchmark user.

\- Total measured requests: 150,000.

\- Correct responses: 100%.



\### Throughput results (requests/sec)



| Workers | Primary | Replica | Distributed |

|---|---:|---:|---:|

| 2 | 336.57 | 353.59 | 345.22 |

| 5 | 2405.07 | 2500.70 | 2349.38 |

| 10 | 2701.71 | 2946.87 | 2970.15 |

| 25 | 2933.97 | 2780.08 | 2678.20 |

| 50 | 2804.34 | 2668.11 | 2570.77 |



\### Average latency results (ms)



| Workers | Primary | Replica | Distributed |

|---|---:|---:|---:|

| 2 | 5.9329 | 5.6453 | 5.7823 |

| 5 | 2.0584 | 1.9837 | 2.1070 |

| 10 | 3.6022 | 3.3390 | 3.3141 |

| 25 | 8.3692 | 8.8493 | 9.2069 |

| 50 | 17.4109 | 18.2970 | 19.0421 |



\### P95 latency results (ms)



| Workers | Primary | Replica | Distributed |

|---|---:|---:|---:|

| 2 | 10.2407 | 10.0789 | 10.1363 |

| 5 | 4.3308 | 4.0869 | 3.9108 |

| 10 | 5.8208 | 5.2797 | 5.1703 |

| 25 | 14.6060 | 15.2058 | 16.2597 |

| 50 | 30.9321 | 32.2965 | 36.1834 |



\### Key findings



At 10 concurrent workers, distributed reads compared with primary-only reads achieved:



\- Throughput improvement: 9.94%.

\- Average latency reduction: 8.00%.

\- P95 latency reduction: 11.18%.

\- Throughput speedup: approximately 1.10x.



Increasing distributed workers from 10 to 50 reduced throughput by 13.45% and increased average latency approximately 5.75 times.



\### Limitations



\- Both databases share the same physical hardware.

\- Each configuration was measured once.

\- Hardware utilization was not profiled.

\- Odd worker counts produced slightly uneven read distribution.

\- Benchmark used direct database connections, not Spring Boot API requests.

\- No concurrent write workload was included.

\- Automatic failover and application-level read routing have not been implemented.

\- Replication traffic is not encrypted with TLS in this local experiment.



\### Concepts learned



\- Primary-replica architecture.

\- Synchronous vs asynchronous replication.

\- Binary logs and relay logs.

\- Global Transaction Identifiers (GTID).

\- Replication lag.

\- Stale reads.

\- Eventual consistency.

\- Read-after-write consistency.

\- Read scalability.

\- Resource contention and saturation.

\- Principle of least privilege.



\### Conclusion



Database replication improves the potential for read scalability and availability. However, adding database instances does not guarantee proportional performance improvement, especially when instances share the same hardware. Independent hardware, appropriate read routing and consistency requirements must be considered when designing production systems.



\## Step 4 — Database Sharding



\### Objective



Implement horizontal database partitioning using two independent MySQL instances and evaluate routing, migration, data integrity, read scalability and rebalancing.



\### Architecture



\- Original MySQL: port 3307, server ID 1

\- Shard 0: port 3309, server ID 3

\- Shard 1: port 3310, server ID 4

\- Separate Docker volumes for each shard

\- Identical table schemas and secondary indexes

\- Shard key: short\_code

\- Routing algorithm: CRC32(short\_code) % 2



\### Migration results



| Metric | Result |

|---|---:|

| Total records | 1,000,000 |

| Shard 0 | 500,001 |

| Shard 1 | 499,999 |

| Batch size | 5,000 |

| Migration time | 31.77 seconds |

| Migration throughput | 31,476.13 records/sec |

| Misplaced records | 0 |

| SHA-256 integrity verification | Passed |



Original record IDs and URL mappings were preserved. Both shards matched their expected SHA-256 checksums.



\### Automatic read/write routing



Implemented application-level shard routing in Python.



\- Deterministic shard selection using CRC32.

\- Automatic database connection selection.

\- Reads from existing sharded records.

\- Writes to a separate routing\_experiment table.

\- Successful read-after-write verification.

\- Unknown record handling.

\- All routing tests passed.



The original benchmark dataset remains unchanged.



\### Concurrent read benchmark



10,000 measured requests per configuration, using identical deterministic workloads and persistent database connections.



| Workers | Single req/s | Sharded req/s | Improvement |

|---:|---:|---:|---:|

| 1 | 937.40 | 922.65 | -1.57% |

| 5 | 3813.48 | 4192.14 | +9.93% |

| 10 | 3734.45 | 4101.53 | +9.83% |

| 25 | 3831.98 | 3724.67 | -2.80% |

| 50 | 3777.25 | 3458.34 | -8.44% |



All 100,000 measured responses were correct.



At five concurrent workers:



\- Throughput improvement: 9.93%

\- Average latency: 1.3026 ms to 1.1791 ms

\- P95 latency: 2.1496 ms to 1.7101 ms

\- P95 latency reduction: 20.45%



\### Rebalancing experiment



Simulated increasing the shard count from two to three using modulo-based hashing.



| Metric | Result |

|---|---:|

| New Shard 0 | 333,364 |

| New Shard 1 | 333,034 |

| New Shard 2 | 333,602 |

| Records moved | 666,610 |

| Records unchanged | 333,390 |

| Percentage moved | 66.66% |

| Movement between existing shards | 333,008 |



Modulo-based hashing causes extensive data movement when the number of shards changes. Consistent hashing can reduce unnecessary movement.



\### Key system design learnings



\- Replication copies data; sharding divides data.

\- Sharding enables horizontal storage and workload scaling.

\- A good shard key should distribute records evenly and support common queries.

\- Deterministic hashing ensures stable record routing.

\- Balanced data distribution does not guarantee balanced traffic.

\- Cross-shard joins and transactions introduce complexity.

\- Independent auto-increment IDs can create global ID collisions.

\- Hot shards can become performance bottlenecks.

\- Consistent hashing reduces rebalancing overhead.



\### Experimental limitations



\- All database containers run on the same physical laptop.

\- Each benchmark configuration was measured once.

\- Sharded workers maintain twice as many connections as single-database workers.

\- Resource contention was not independently profiled.

\- Benchmarks measured reads, not concurrent write scalability.

\- Rebalancing was simulated, not physically performed.

\- Spring Boot application-level sharding has not been integrated.



\### Files created



\- shard\_router.py

\- migrate\_shards.py

\- verify\_shards.py

\- shard\_operations.py

\- benchmark\_sharding.py

\- rebalancing.py



\### Status



Database sharding experiment completed on 16 December 2026.



Next concept: Consistent hashing.



\## Step 5 — Consistent Hashing



\### Objective



Implement consistent hashing from scratch and compare its rebalancing behaviour with modulo-based hashing using one million keys.



\### Implementation



\- Deterministic MD5 hashing for ring positions.

\- Sorted circular hash ring.

\- Binary search using bisect.

\- Clockwise successor selection.

\- Circular wraparound.

\- Dynamic node addition and removal.

\- Configurable virtual nodes.

\- Duplicate node protection.

\- Hash collision detection.



\### Basic Experiment



Tested ten keys using one position per physical shard. Adding a third shard resulted in zero key movements because none of the sampled keys belonged to its assigned region.



This demonstrated the limitations of small samples and single-position rings.



\### Virtual Node Experiment



Tested 10,000 keys with 100 virtual nodes per shard.



\- Before addition: Shard 0 = 4,820; Shard 1 = 5,180.

\- After addition: Shard 0 = 3,003; Shard 1 = 3,588; Shard 2 = 3,409.

\- Records moved: 3,409.

\- Percentage moved: 34.09%.



\### Final Benchmark — One Million Keys



| Algorithm | Records moved | Percentage moved |

|---|---:|---:|

| Modulo hashing | 666,610 | 66.66% |

| Consistent hashing — 1 VN | 347,677 | 34.77% |

| Consistent hashing — 10 VN | 254,695 | 25.47% |

| Consistent hashing — 100 VN | 339,504 | 33.95% |

| Consistent hashing — 256 VN | 343,372 | 34.34% |



\### Distribution After Adding Third Shard



| Virtual nodes | Shard 0 | Shard 1 | Shard 2 |

|---:|---:|---:|---:|

| 1 | 113,738 | 538,585 | 347,677 |

| 10 | 331,012 | 414,293 | 254,695 |

| 100 | 305,521 | 354,975 | 339,504 |

| 256 | 307,271 | 349,357 | 343,372 |



\### Execution Time



\- 1 virtual node: 4.70 seconds.

\- 10 virtual nodes: 4.68 seconds.

\- 100 virtual nodes: 5.13 seconds.

\- 256 virtual nodes: 5.53 seconds.



\### Integrity Verification



All four configurations passed the following tests:



\- Zero unnecessary movements between existing shards.

\- All moved keys assigned to the newly added shard.

\- Removing the new shard affected exactly its assigned keys.

\- All one million original mappings restored.



\### Selected Configuration



256 virtual nodes per physical shard provided the best three-shard distribution among the tested configurations.



Compared with modulo hashing:



\- Record movement reduced from 666,610 to 343,372.

\- 323,238 fewer records require migration.

\- Relative reduction in movement: 48.49%.



\### Key Learnings



\- Consistent hashing minimizes redistribution during membership changes.

\- Virtual nodes improve data distribution.

\- Lower migration volume does not necessarily mean better load balance.

\- Binary search enables efficient ring lookups.

\- Consistent hashing does not independently solve hot-key problems.

\- Actual data migration requires additional coordination.

\- Consistent hashing is useful in distributed caches, databases and storage systems.



\### Complexity



For N physical nodes and V virtual nodes per physical node:



\- Lookup complexity: O(log(N × V)).

\- Ring storage complexity: O(N × V).



\### Limitations



\- Experiments simulated key assignments in memory.

\- No physical database migration was performed.

\- Modulo hashing uses CRC32, while consistent hashing uses MD5.

\- Execution times include multiple operations and are not isolated lookup benchmarks.

\- Each configuration was measured once.

\- The best virtual node count depends on the workload and ring configuration.

\- Spring Boot integration remains pending.



\### Files Created



\- consistent\_hashing.py

\- benchmark\_consistent\_hashing.py



\### Status



Consistent hashing implementation and experiments completed on 16 December 2026.



All five Block 2 data storage experiments have been completed.



\## 6. Actual Spring Boot Sharding Integration



\### Implementation



\- Integrated two independent MySQL shards into the Spring Boot application.

\- Implemented deterministic shard routing using CRC32(shortCode) % 2.

\- Configured separate HikariCP connection pools using JdbcTemplate.

\- Implemented Redis-based atomic global ID generation.

\- Used Base62 encoding to generate unique short codes.

\- Enabled Redis AOF persistence with appendfsync always.

\- Implemented startup safety checks to detect missing or outdated global ID counters.

\- Retained the original MySQL database without modifying its existing records.



\### Data Migration



\- Original records: 147

\- Migration duration: 0.0502 seconds

\- Shard 0 migrated records: 71

\- Shard 1 migrated records: 76

\- All migrated records verified successfully.



\### Concurrent Write Benchmark



| Metric | Result |

|---|---:|

| Virtual users | 20 |

| Total requests | 1,000 |

| Successful requests | 1,000 |

| Failed requests | 0 |

| Execution time | 4.4 seconds |

| Throughput | 227.18 requests/sec |

| Average latency | 86.23 ms |

| P95 latency | 139.65 ms |

| Success rate | 100% |



\### Final Database Integrity



| Metric | Result |

|---|---:|

| Shard 0 records | 567 |

| Shard 1 records | 581 |

| Total records | 1,148 |

| Globally unique IDs | 1,148 |

| Globally unique short codes | 1,148 |

| Duplicate IDs | 0 |

| Duplicate short codes | 0 |

| Misplaced records | 0 |

| Invalid Base62 codes | 0 |

| Redis global counter | 1,203 |

| Original database records | 147 |



All global integrity checks passed.



\### Redirect Performance Benchmarks



All benchmarks used 50 virtual users for 30 seconds.



| Configuration | Requests/sec | Avg latency | P95 latency |

|---|---:|---:|---:|

| Block 1: Single app | 1,884.06 | 26.11 ms | 71 ms |

| Block 1: Three apps | 3,304.17 | 14.93 ms | 28.19 ms |

| Hot key, pool size 5 | 975.12 | 50.64 ms | 132.59 ms |

| Distributed keys, pool size 5 | 3,057.57 | 16.13 ms | 31.28 ms |

| Hot key, pool size 10 | 2,174.02 | 22.75 ms | 59.77 ms |

| Distributed keys, pool size 10 | 3,186.73 | 15.46 ms | 29.25 ms |



All redirect benchmarks achieved 100% successful HTTP 302 responses.



\### Connection Pool Optimization



Increased HikariCP maximum pool size from 5 to 10.



\- Hot key throughput improved by 122.95%.

\- Hot key average latency decreased by 55.08%.

\- Distributed throughput improved by 4.22%.

\- Distributed average latency decreased by 4.15%.



Selected pool size: 10 connections per pool.



\### Key Learnings



\- Balanced data distribution does not guarantee balanced traffic distribution.

\- Hot keys can overload individual database shards.

\- Connection pool configuration significantly influences application performance.

\- Redis atomic operations can coordinate ID generation across multiple application instances.

\- Local database uniqueness constraints cannot independently guarantee global uniqueness.

\- Consistent hashing reduces data movement during shard expansion.

\- Sharding improves data scalability but does not automatically improve request throughput.



\### Limitations



\- All components were deployed on a single laptop.

\- Benchmarks were individual runs without identical warm-up conditions.

\- Connection pool waiting time was not directly measured.

\- The application uses modulo-based sharding; consistent hashing was evaluated separately.

\- Database replication was tested separately and is not integrated into the active request path.

\- Redis and individual shards remain single points of failure.

\- Startup counter validation does not protect against every runtime failure or recovery scenario.

\- Redis caching and rate limiting are not yet implemented.



\### Next Block



Block 3 — Redis Caching and Rate Limiting.

