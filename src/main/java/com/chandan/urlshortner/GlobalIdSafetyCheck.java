package com.chandan.urlshortner;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.boot.ApplicationRunner;
import org.springframework.boot.ApplicationArguments;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;

@Component
public class GlobalIdSafetyCheck implements ApplicationRunner {

    private final JdbcTemplate shard0;
    private final JdbcTemplate shard1;
    private final StringRedisTemplate redisTemplate;

    private static final String COUNTER_KEY = "url:global_id";

    // Original database's AUTO_INCREMENT was 202
    private static final long MIGRATION_ID_FLOOR = 201L;

    public GlobalIdSafetyCheck(
            @Qualifier("shard0JdbcTemplate") JdbcTemplate shard0,
            @Qualifier("shard1JdbcTemplate") JdbcTemplate shard1,
            StringRedisTemplate redisTemplate) {

        this.shard0 = shard0;
        this.shard1 = shard1;
        this.redisTemplate = redisTemplate;
    }

    @Override
    public void run(ApplicationArguments args) {

        String sql = """
            SELECT COALESCE(MAX(id), 0)
            FROM url_mapping
            """;

        long max0 = shard0.queryForObject(sql, Long.class);
        long max1 = shard1.queryForObject(sql, Long.class);

        long requiredFloor = Math.max(
            MIGRATION_ID_FLOOR,
            Math.max(max0, max1)
        );

        String value = redisTemplate.opsForValue()
                .get(COUNTER_KEY);

        if (value == null) {
            throw new IllegalStateException(
                "Global ID counter is missing"
            );
        }

        long counter = Long.parseLong(value);

        if (counter < requiredFloor) {
            throw new IllegalStateException(
                "Unsafe Redis counter: " + counter
                + ", required minimum: " + requiredFloor
            );
        }

        System.out.println(
            "Global ID safety check passed"
        );

        System.out.println("Shard 0 max ID: " + max0);
        System.out.println("Shard 1 max ID: " + max1);
        System.out.println("Redis counter: " + counter);
    }
}