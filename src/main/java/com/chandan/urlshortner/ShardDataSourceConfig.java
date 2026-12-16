package com.chandan.urlshortner;

import javax.sql.DataSource;

import com.zaxxer.hikari.HikariDataSource;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Primary;
import org.springframework.jdbc.core.JdbcTemplate;

@Configuration
public class ShardDataSourceConfig {

    @Bean(name = "dataSource")
    @Primary
    public DataSource primaryDataSource(
            @Value("${spring.datasource.url}") String url,
            @Value("${spring.datasource.username}") String username,
            @Value("${spring.datasource.password}") String password) {

        return createDataSource(
                url, username, password, "PrimaryPool");
    }

    @Bean(name = "shard0DataSource")
    public DataSource shard0DataSource(
            @Value("${app.shard0.url}") String url,
            @Value("${app.shard0.username}") String username,
            @Value("${app.shard0.password}") String password) {

        return createDataSource(
                url, username, password, "Shard0Pool");
    }

    @Bean(name = "shard1DataSource")
    public DataSource shard1DataSource(
            @Value("${app.shard1.url}") String url,
            @Value("${app.shard1.username}") String username,
            @Value("${app.shard1.password}") String password) {

        return createDataSource(
                url, username, password, "Shard1Pool");
    }

    @Bean(name = "shard0JdbcTemplate")
    public JdbcTemplate shard0JdbcTemplate(
            @Qualifier("shard0DataSource") DataSource dataSource) {

        return new JdbcTemplate(dataSource);
    }

    @Bean(name = "shard1JdbcTemplate")
    public JdbcTemplate shard1JdbcTemplate(
            @Qualifier("shard1DataSource") DataSource dataSource) {

        return new JdbcTemplate(dataSource);
    }

    private DataSource createDataSource(
            String url,
            String username,
            String password,
            String poolName) {

        HikariDataSource dataSource = new HikariDataSource();

        dataSource.setJdbcUrl(url);
        dataSource.setUsername(username);
        dataSource.setPassword(password);
        dataSource.setPoolName(poolName);

        dataSource.setMaximumPoolSize(10);
        dataSource.setMinimumIdle(1);
        dataSource.setConnectionTimeout(5000);

        return dataSource;
    }
}