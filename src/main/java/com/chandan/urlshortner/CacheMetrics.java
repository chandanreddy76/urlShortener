package com.chandan.urlshortner;

import java.util.Map;
import java.util.concurrent.atomic.AtomicLong;

import org.springframework.stereotype.Component;

@Component
public class CacheMetrics {

    private final AtomicLong cacheHits =
            new AtomicLong();

    private final AtomicLong cacheMisses =
            new AtomicLong();

    private final AtomicLong databaseLookups =
            new AtomicLong();

    private final AtomicLong locksAcquired =
            new AtomicLong();

    private final AtomicLong lockContentions =
            new AtomicLong();

    private final AtomicLong coalescedRequests =
            new AtomicLong();

    private final AtomicLong fallbacks =
            new AtomicLong();

    private final AtomicLong negativeCacheHits = 
            new AtomicLong();

    public void recordCacheHit() {
        cacheHits.incrementAndGet();
    }

    public void recordCacheMiss() {
        cacheMisses.incrementAndGet();
    }

    public void recordDatabaseLookup() {
        databaseLookups.incrementAndGet();
    }

    public void recordLockAcquired() {
        locksAcquired.incrementAndGet();
    }

    public void recordLockContention() {
        lockContentions.incrementAndGet();
    }

    public void recordCoalescedRequest() {
        coalescedRequests.incrementAndGet();
    }

    public void recordFallback() {
        fallbacks.incrementAndGet();
    }

    public void recordNegativeCacheHit() {
        negativeCacheHits.incrementAndGet();
    }

    public Map<String, Long> snapshot() {
        return Map.of(
            "cacheHits", cacheHits.get(),
            "cacheMisses", cacheMisses.get(),
            "databaseLookups", databaseLookups.get(),
            "locksAcquired", locksAcquired.get(),
            "lockContentions", lockContentions.get(),
            "coalescedRequests", coalescedRequests.get(),
            "fallbacks", fallbacks.get(),
            "negativeCacheHits", negativeCacheHits.get()
        );
    }
}