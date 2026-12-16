package com.chandan.urlshortner;

import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;

@Component
public class GlobalIdGenerator {

    private static final String COUNTER_KEY = "url:global_id";

    private final StringRedisTemplate redisTemplate;

    public GlobalIdGenerator(StringRedisTemplate redisTemplate) {
        this.redisTemplate = redisTemplate;
    }

    public long nextId() {

        Long id = redisTemplate.execute(
            new org.springframework.data.redis.core.script.DefaultRedisScript<>(
                """
                if redis.call('EXISTS', KEYS[1]) == 0 then
                    return redis.error_reply('Global ID counter is missing')
                end
                return redis.call('INCR', KEYS[1])
                """,
                Long.class
            ),
            java.util.List.of(COUNTER_KEY)
        );

        if (id == null || id <= 0) {
            throw new IllegalStateException(
                "Failed to generate global ID"
            );
        }

        return id;
    }
}