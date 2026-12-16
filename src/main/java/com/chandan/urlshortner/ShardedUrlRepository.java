package com.chandan.urlshortner;

import java.time.LocalDateTime;
import java.util.Optional;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.dao.EmptyResultDataAccessException;
import org.springframework.stereotype.Repository;

@Repository
public class ShardedUrlRepository {

    private final JdbcTemplate shard0;
    private final JdbcTemplate shard1;
    private final ShardRouter shardRouter;

    public ShardedUrlRepository(
            @Qualifier("shard0JdbcTemplate") JdbcTemplate shard0,
            @Qualifier("shard1JdbcTemplate") JdbcTemplate shard1,
            ShardRouter shardRouter) {

        this.shard0 = shard0;
        this.shard1 = shard1;
        this.shardRouter = shardRouter;
    }

    private JdbcTemplate getJdbcTemplate(String shortUrl) {

        int shard = shardRouter.getShard(shortUrl);

        return shard == 0 ? shard0 : shard1;
    }

    public void save(long id, String shortUrl,
                     String originalUrl) {

        JdbcTemplate jdbc = getJdbcTemplate(shortUrl);

        String sql = """
            INSERT INTO url_mapping
            (id, short_url, original_url, created_at)
            VALUES (?, ?, ?, ?)
            """;

        jdbc.update(
            sql,
            id,
            shortUrl,
            originalUrl,
            LocalDateTime.now()
        );
    }

    public Optional<String> findByShortUrl(String shortUrl) {

        JdbcTemplate jdbc = getJdbcTemplate(shortUrl);

        String sql = """
            SELECT original_url
            FROM url_mapping
            WHERE short_url = ?
            """;

        try {
            String originalUrl = jdbc.queryForObject(
                sql,
                String.class,
                shortUrl
            );

            return Optional.ofNullable(originalUrl);

        } catch (EmptyResultDataAccessException e) {
            return Optional.empty();
        }
    }
}