# Block 3 — Caching and Distributed Rate Limiting

## Objectives

- Reduce database workload using Redis caching.
- Prevent cache stampede, penetration and avalanche.
- Implement distributed rate limiting across three application instances.
- Verify fault isolation and automatic recovery.

## Implementation

- Cache-aside architecture using dedicated Redis.
- Positive cache TTL: 600–720 seconds.
- Negative cache TTL: 60–70 seconds.
- LRU eviction with 128 MB cache memory.
- Distributed locking using SET NX with expiration.
- Atomic lock release using Lua and unique ownership tokens.
- Negative caching using a NOT_FOUND marker.
- Cache invalidation after URL creation.
- TTL jitter to reduce synchronized expiration.
- Atomic fixed-window rate limiting using Lua.
- Separate Redis instances for caching, global IDs and rate limiting.
- Application-level cache metrics.

## Rate Limiting Configuration

- Redirect requests: 100 per 60 seconds per client IP.
- URL creation: 20 per 60 seconds per client IP.
- HTTP 429 with Retry-After header.
- Fail-open behaviour during Redis outages.

## Performance Benchmarks

Main benchmarks used 50 virtual users for 30 seconds with rate limiting disabled.

| Metric | Without Cache | Final Cache |
|---|---:|---:|
| Hot-key requests/sec | 3227.65 | 4215.38 |
| Hot-key average latency | 15.30 ms | 11.66 ms |
| Hot-key p95 latency | 38.31 ms | 19.28 ms |
| Distributed requests/sec | 4504.12 | 4432.19 |
| Distributed average latency | 10.93 ms | 11.08 ms |
| Distributed p95 latency | 17.96 ms | 17.89 ms |

### Final Results

- Hot-key throughput improved by 30.60%.
- Hot-key p95 latency decreased by 49.67%.
- 259,491 successful redirects across both main benchmarks.
- 100% warm-cache hit ratio.
- Zero URL database lookup attempts.
- Zero unexpected HTTP responses.

## Cache Stampede Protection

- 35 initial cache misses.
- 34 coalesced requests.
- Only one database lookup.
- Zero fallbacks.

## Concurrent Negative Caching

- 50 virtual users.
- 5,969 requests.
- All requests correctly returned HTTP 404.
- 5,968 negative cache hits.
- One database lookup.
- 69 coalesced requests.
- Zero fallbacks.

## Distributed Rate Limiting

Concurrent test:

- 50 virtual users.
- 1,000 requests.
- 100 successful redirects.
- 900 rejected requests.
- Zero unexpected responses.
- Zero database lookups.

URL creation test:

- 25 requests.
- 20 successful creations.
- Five rejected requests.
- Exactly 20 global IDs allocated.

## Failure Recovery

- Cache Redis outage: database fallback verified.
- Rate limiter Redis outage: fail-open verified.
- Global ID Redis remained unaffected.
- Automatic Redis recovery without application restart verified.

## Architecture

Client → Nginx → Three Spring Boot instances

Shared infrastructure:

- Two MySQL shards.
- Persistent Redis for global ID generation.
- Dedicated Redis for caching and distributed locks.
- Dedicated Redis for rate limiting.

## Limitations and Trade-offs

- Fixed-window rate limiting permits bursts near window boundaries.
- Fail-open prioritizes availability over strict enforcement.
- IP-based rate limiting may affect users sharing an IP.
- Redis lock eviction and expiration can weaken mutual exclusion.
- Cache invalidation is best-effort and concurrent races remain possible.
- Diagnostic endpoints require access restrictions before public deployment.
- Benchmarks are individual local runs, not production capacity guarantees.
- Bloom filters were studied but not implemented.
- Negative cache invalidation final state was verified, but the initial negative marker was not captured.

## Next Block

Asynchronous processing, message queues, Kafka, event-driven architecture and click analytics.