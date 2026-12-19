package com.chandan.urlshortner;

import java.time.Duration;

import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Primary;
import org.springframework.data.redis.connection.RedisStandaloneConfiguration;
import org.springframework.data.redis.connection.lettuce.LettuceClientConfiguration;
import org.springframework.data.redis.connection.lettuce.LettuceConnectionFactory;
import org.springframework.data.redis.core.StringRedisTemplate;

import io.lettuce.core.ClientOptions;
import io.lettuce.core.SocketOptions;

@Configuration
public class RedisConfig {

    // Global ID Redis connection
    @Primary
    @Bean(name = "redisConnectionFactory")
    public LettuceConnectionFactory idRedisConnectionFactory(
            @Value("${spring.data.redis.host}") String host,
            @Value("${spring.data.redis.port}") int port) {

        return new LettuceConnectionFactory(
                new RedisStandaloneConfiguration(host, port));
    }

    // Cache Redis connection
    @Bean(name = "cacheRedisConnectionFactory")
    public LettuceConnectionFactory cacheRedisConnectionFactory(
            @Value("${app.cache.redis.host}") String host,
            @Value("${app.cache.redis.port}") int port) {

        RedisStandaloneConfiguration redisConfig =
                new RedisStandaloneConfiguration(host, port);

        SocketOptions socketOptions = SocketOptions.builder()
                .connectTimeout(Duration.ofMillis(500))
                .build();

        ClientOptions clientOptions = ClientOptions.builder()
                .socketOptions(socketOptions)
                .disconnectedBehavior(
                        ClientOptions.DisconnectedBehavior.REJECT_COMMANDS)
                .build();

        LettuceClientConfiguration clientConfig =
                LettuceClientConfiguration.builder()
                        .commandTimeout(Duration.ofMillis(200))
                        .clientOptions(clientOptions)
                        .build();

        return new LettuceConnectionFactory(redisConfig, clientConfig);
    }

    // Rate limiting Redis connection
    @Bean(name = "rateLimitRedisConnectionFactory")
    public LettuceConnectionFactory rateLimitRedisConnectionFactory(
            @Value("${app.rate-limit.redis.host}") String host,
            @Value("${app.rate-limit.redis.port}") int port) {

        RedisStandaloneConfiguration redisConfig =
                new RedisStandaloneConfiguration(host, port);

        SocketOptions socketOptions = SocketOptions.builder()
                .connectTimeout(Duration.ofMillis(500))
                .build();

        ClientOptions clientOptions = ClientOptions.builder()
                .socketOptions(socketOptions)
                .disconnectedBehavior(
                        ClientOptions.DisconnectedBehavior.REJECT_COMMANDS)
                .build();

        LettuceClientConfiguration clientConfig =
                LettuceClientConfiguration.builder()
                        .commandTimeout(Duration.ofMillis(200))
                        .clientOptions(clientOptions)
                        .build();

        return new LettuceConnectionFactory(redisConfig, clientConfig);
    }

    // Global ID Redis template
    @Primary
    @Bean(name = "stringRedisTemplate")
    public StringRedisTemplate idRedisTemplate(
            @Qualifier("redisConnectionFactory")
            LettuceConnectionFactory factory) {

        return new StringRedisTemplate(factory);
    }

    // Cache Redis template
    @Bean(name = "cacheRedisTemplate")
    public StringRedisTemplate cacheRedisTemplate(
            @Qualifier("cacheRedisConnectionFactory")
            LettuceConnectionFactory factory) {

        return new StringRedisTemplate(factory);
    }

    // Rate limiting Redis template
    @Bean(name = "rateLimitRedisTemplate")
    public StringRedisTemplate rateLimitRedisTemplate(
            @Qualifier("rateLimitRedisConnectionFactory")
            LettuceConnectionFactory factory) {

        return new StringRedisTemplate(factory);
    }
}