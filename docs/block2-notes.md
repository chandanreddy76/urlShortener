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

