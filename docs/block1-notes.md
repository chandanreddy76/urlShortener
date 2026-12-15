\# Block 1 — Horizontal Scaling and Load Balancing



\## Objective



Transform a single-instance URL Shortener into a horizontally scaled backend system using Docker, Nginx and a shared MySQL database.



\## Technologies



\- Java 21

\- Spring Boot

\- MySQL

\- Docker and Docker Compose

\- Nginx

\- k6



\## Implementation



\- Containerized the Spring Boot application.

\- Configured three independent application instances.

\- Connected all instances to a shared MySQL database.

\- Implemented Nginx Round Robin load balancing.

\- Added a /whoami endpoint to identify application instances.

\- Configured a dynamic base URL using environment variables.

\- Configured passive upstream failure handling in Nginx.



\## Load Testing Configuration



\- Virtual users: 50

\- Duration: 30 seconds

\- Warm-up: 10 virtual users for 10 seconds

\- Endpoint: GET /1

\- Expected response: HTTP 302

\- Redirect following: Disabled



\## Benchmark Results



| Metric | Single Instance | Three Instances |

|---|---:|---:|

| Total requests | 56,545 | 99,180 |

| Requests/sec | 1,884.06 | 3,304.17 |

| Average latency | 26.11 ms | 14.93 ms |

| p95 latency | 71 ms | 28.19 ms |

| Failure rate | 0% | 0% |

| Successful checks | 100% | 100% |



\## Performance Improvements



\- Throughput increased by 75.38%.

\- Average latency decreased by 42.82%.

\- p95 latency decreased by 60.30%.

\- Achieved approximately 1.75x throughput.

\- Both configurations completed all requests successfully.



\## Key Learnings



\- Horizontal scaling distributes workload across multiple application instances.

\- Load balancing improves resource utilization.

\- Shared databases allow multiple application instances to access the same URL mappings.

\- Scaling does not necessarily produce linear performance gains.

\- Nginx and MySQL remain single points of failure.



\## Benchmark Limitations



\- All containers and the load generator ran on the same laptop.

\- Only one measured run per configuration is recorded.

\- The benchmark repeatedly accessed one existing URL mapping.

\- The single-instance configuration used stopped upstream containers rather than a dedicated single-upstream Nginx configuration.

\- These results represent local redirect performance, not maximum production capacity.



\## Conclusion



The horizontally scaled URL Shortener demonstrated improved throughput and reduced response latency while maintaining a 100% success rate during the measured load tests.

