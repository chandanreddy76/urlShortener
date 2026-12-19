package com.chandan.urlshortner;

import java.time.Duration;
import java.util.List;
import java.util.UUID;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.dao.DataAccessException;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.core.script.DefaultRedisScript;
import org.springframework.stereotype.Service;

@Service
public class RedisLockService {

    private static final String LOCK_PREFIX = "lock:url:";

    private static final Duration LOCK_TTL =
            Duration.ofSeconds(5);

    private static final DefaultRedisScript<Long> RELEASE_SCRIPT =
            new DefaultRedisScript<>(
                """
                if redis.call('GET', KEYS[1]) == ARGV[1] then
                    return redis.call('DEL', KEYS[1])
                else
                    return 0
                end
                """,
                Long.class
            );

    private final StringRedisTemplate redisTemplate;

    public RedisLockService(
            @Qualifier("cacheRedisTemplate")
            StringRedisTemplate redisTemplate) {

        this.redisTemplate = redisTemplate;
    }

    public enum LockStatus {
        ACQUIRED,
        BUSY,
        UNAVAILABLE
    }

    public record LockResult(
            LockStatus status,
            String token) {
    }

    public LockResult tryAcquire(String shortCode) {

        String lockKey = LOCK_PREFIX + shortCode;
        String token = UUID.randomUUID().toString();

        try {
            Boolean acquired = redisTemplate.opsForValue()
                    .setIfAbsent(lockKey, token, LOCK_TTL);

            if (Boolean.TRUE.equals(acquired)) {
                return new LockResult(
                        LockStatus.ACQUIRED, token);
            }

            if (Boolean.FALSE.equals(acquired)) {
                return new LockResult(
                        LockStatus.BUSY, null);
            }

            return new LockResult(
                    LockStatus.UNAVAILABLE, null);

        } catch (DataAccessException e) {

            return new LockResult(
                    LockStatus.UNAVAILABLE, null);
        }
    }

    public void release(String shortCode, String token) {

        if (token == null) {
            return;
        }

        try {
            redisTemplate.execute(
                    RELEASE_SCRIPT,
                    List.of(LOCK_PREFIX + shortCode),
                    token
            );

        } catch (DataAccessException e) {
            // Best-effort release.
            // The lock lease expires automatically.
        }
    }
}