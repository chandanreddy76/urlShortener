package com.chandan.urlshortner;

import java.time.Duration;
import java.util.concurrent.ThreadLocalRandom;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.dao.DataAccessException;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;

@Service
public class UrlCacheService {

    private static final String KEY_PREFIX = "url:cache:";
    private static final String NOT_FOUND_MARKER = "__NOT_FOUND__";

    private final StringRedisTemplate redisTemplate;
    private final long ttlSeconds;
    private final long negativeTtlSeconds;
    private final long ttlJitterSeconds;
    private final long negativeTtlJitterSeconds;

    public UrlCacheService(
            @Qualifier("cacheRedisTemplate")
            StringRedisTemplate redisTemplate,

            @Value("${app.cache.ttl-seconds}")
            long ttlSeconds,

            @Value("${app.cache.negative-ttl-seconds}")
            long negativeTtlSeconds,

            @Value("${app.cache.ttl-jitter-seconds}")
            long ttlJitterSeconds,

            @Value("${app.cache.negative-ttl-jitter-seconds}")
            long negativeTtlJitterSeconds) {

        this.redisTemplate = redisTemplate;
        this.ttlSeconds = ttlSeconds;
        this.negativeTtlSeconds = negativeTtlSeconds;
        this.ttlJitterSeconds = ttlJitterSeconds;
        this.negativeTtlJitterSeconds = negativeTtlJitterSeconds;
    }

    public String get(String shortCode) {
        try {
            return redisTemplate.opsForValue()
                    .get(KEY_PREFIX + shortCode);
        } catch (DataAccessException e) {
            return null;
        }
    }

    private Duration calculateTtl(long base, long jitter) {
        long random = ThreadLocalRandom.current()
                .nextLong(jitter + 1);

        return Duration.ofSeconds(base + random);
    }

    public void put(String shortCode, String originalUrl) {
        try {
            redisTemplate.opsForValue().set(
                    KEY_PREFIX + shortCode,
                    originalUrl,
                    calculateTtl(ttlSeconds, ttlJitterSeconds)
            );
        } catch (DataAccessException e) {
            // Cache failure should not prevent redirection.
        }
    }

    public void putNotFound(String shortCode) {
        try {
            redisTemplate.opsForValue().set(
                    KEY_PREFIX + shortCode,
                    NOT_FOUND_MARKER,
                    calculateTtl(
                            negativeTtlSeconds,
                            negativeTtlJitterSeconds
                    )
            );
        } catch (DataAccessException e) {
            // Negative caching is best-effort.
        }
    }

    public boolean isNotFound(String value) {
        return NOT_FOUND_MARKER.equals(value);
    }

    public void invalidate(String shortCode) {
        try {
            redisTemplate.delete(KEY_PREFIX + shortCode);
        } catch (DataAccessException e) {
            // Cache failure should not prevent URL creation.
        }
    }
}