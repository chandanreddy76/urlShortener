package com.chandan.urlshortner;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

import java.util.Optional;

@Service
public class UrlService {

    private static final int MAX_RETRIES = 10;
    private static final long RETRY_DELAY_MS = 20;

    private final ShardedUrlRepository repository;
    private final GlobalIdGenerator globalIdGenerator;
    private final UrlCacheService cacheService;
    private final RedisLockService lockService;
    private final CacheMetrics cacheMetrics;
    private final boolean stampedeProtection;

    public UrlService(
            ShardedUrlRepository repository,
            GlobalIdGenerator globalIdGenerator,
            UrlCacheService cacheService,
            RedisLockService lockService,
            CacheMetrics cacheMetrics,
            @Value("${app.cache.stampede-protection:false}")
            boolean stampedeProtection) {

        this.repository = repository;
        this.globalIdGenerator = globalIdGenerator;
        this.cacheService = cacheService;
        this.lockService = lockService;
        this.cacheMetrics = cacheMetrics;
        this.stampedeProtection = stampedeProtection;
    }

    public String shorten(String originalUrl) {

        if (originalUrl == null ||
                originalUrl.isBlank() ||
                cacheService.isNotFound(originalUrl)) {

            throw new ResponseStatusException(
                    HttpStatus.BAD_REQUEST,
                    "Invalid URL"
            );
        }

        long id = globalIdGenerator.nextId();

        String shortCode = Base62.encode(id);

        repository.save(id, shortCode, originalUrl);

        // Remove any previously cached negative entry.
        cacheService.invalidate(shortCode);

        return shortCode;
    }

    public String getOriginalUrl(String shortCode) {

        String cachedUrl = cacheService.get(shortCode);

        // Initial cache lookup
        if (cachedUrl != null) {
            cacheMetrics.recordCacheHit();
            return resolveCachedValue(cachedUrl);
        }

        cacheMetrics.recordCacheMiss();

        // Stampede protection disabled
        if (!stampedeProtection) {
            return loadFromDatabase(shortCode);
        }

        RedisLockService.LockResult lock =
                lockService.tryAcquire(shortCode);

        // Redis unavailable
        if (lock.status() ==
                RedisLockService.LockStatus.UNAVAILABLE) {

            cacheMetrics.recordFallback();

            return loadFromDatabase(shortCode);
        }

        // Lock successfully acquired
        if (lock.status() ==
                RedisLockService.LockStatus.ACQUIRED) {

            cacheMetrics.recordLockAcquired();

            try {

                // Double-check the cache
                cachedUrl = cacheService.get(shortCode);

                if (cachedUrl != null) {

                    cacheMetrics.recordCoalescedRequest();

                    return resolveCachedValue(cachedUrl);
                }

                return loadFromDatabase(shortCode);

            } finally {

                lockService.release(shortCode, lock.token());
            }
        }

        // Another request owns the lock
        cacheMetrics.recordLockContention();

        for (int i = 0; i < MAX_RETRIES; i++) {

            try {

                Thread.sleep(RETRY_DELAY_MS);

            } catch (InterruptedException e) {

                Thread.currentThread().interrupt();

                throw new ResponseStatusException(
                        HttpStatus.SERVICE_UNAVAILABLE,
                        "Request interrupted"
                );
            }

            cachedUrl = cacheService.get(shortCode);

            if (cachedUrl != null) {

                cacheMetrics.recordCoalescedRequest();

                return resolveCachedValue(cachedUrl);
            }
        }

        // Retry limit reached
        cacheMetrics.recordFallback();

        return loadFromDatabase(shortCode);
    }

    private String resolveCachedValue(String cachedValue) {

        if (cacheService.isNotFound(cachedValue)) {

            cacheMetrics.recordNegativeCacheHit();

            throw new ResponseStatusException(
                    HttpStatus.NOT_FOUND,
                    "URL not found"
            );
        }

        return cachedValue;
    }

    private String loadFromDatabase(String shortCode) {

        cacheMetrics.recordDatabaseLookup();

        Optional<String> result =
                repository.findByShortUrl(shortCode);

        if (result.isEmpty()) {

            cacheService.putNotFound(shortCode);

            throw new ResponseStatusException(
                    HttpStatus.NOT_FOUND,
                    "URL not found"
            );
        }

        String originalUrl = result.get();

        cacheService.put(shortCode, originalUrl);

        return originalUrl;
    }
}