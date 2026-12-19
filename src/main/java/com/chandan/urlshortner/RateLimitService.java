package com.chandan.urlshortner;

import java.util.List;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.dao.DataAccessException;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.script.DefaultRedisScript;
import org.springframework.stereotype.Service;

@Service
public class RateLimitService {

    private final StringRedisTemplate redisTemplate;
    private final long windowSeconds;

    private static final DefaultRedisScript<Long> RATE_LIMIT_SCRIPT =
            new DefaultRedisScript<>("""
                local count = redis.call('INCR', KEYS[1])

                if count == 1 then
                    redis.call('EXPIRE', KEYS[1], ARGV[1])
                end

                if count > tonumber(ARGV[2]) then
                    return redis.call('TTL', KEYS[1])
                end

                return -1
                """, Long.class);

    public RateLimitService(
            @Qualifier("rateLimitRedisTemplate")
            StringRedisTemplate redisTemplate,

            @Value("${app.rate-limit.window-seconds}")
            long windowSeconds) {

        this.redisTemplate = redisTemplate;
        this.windowSeconds = windowSeconds;
    }

    public record RateLimitResult(
            boolean allowed,
            long retryAfter,
            boolean degraded
    ) {}

    public RateLimitResult check(
            String clientId,
            String endpoint,
            long limit) {

        String key = "rate:" + endpoint + ":" + clientId;

        try {

            Long result = redisTemplate.execute(
                    RATE_LIMIT_SCRIPT,
                    List.of(key),
                    String.valueOf(windowSeconds),
                    String.valueOf(limit)
            );

            if (result == null) {
                return new RateLimitResult(true, 0, true);
            }

            if (result == -1) {
                return new RateLimitResult(true, 0, false);
            }

            return new RateLimitResult(
                    false,
                    Math.max(1, result),
                    false
            );

        } catch (DataAccessException e) {

            // Fail-open when rate-limit Redis is unavailable.
            return new RateLimitResult(true, 0, true);
        }
    }
}