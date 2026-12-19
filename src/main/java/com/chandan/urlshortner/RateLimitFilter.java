package com.chandan.urlshortner;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;

@Component
public class RateLimitFilter extends OncePerRequestFilter {

    private final RateLimitService rateLimitService;

    @Value("${app.rate-limit.enabled:false}")
    private boolean enabled;

    @Value("${app.rate-limit.redirect-limit}")
    private long redirectLimit;

    @Value("${app.rate-limit.shorten-limit}")
    private long shortenLimit;

    public RateLimitFilter(RateLimitService rateLimitService) {
        this.rateLimitService = rateLimitService;
    }

    @Override
    protected void doFilterInternal(
            HttpServletRequest request,
            HttpServletResponse response,
            FilterChain filterChain)
            throws ServletException, IOException {

        if (!enabled) {
            filterChain.doFilter(request, response);
            return;
        }

        String path = request.getRequestURI();
        String method = request.getMethod();

        String endpoint;
        long limit;

        if ("POST".equals(method) && "/shorten".equals(path)) {

            endpoint = "shorten";
            limit = shortenLimit;

        } else if (
                ("GET".equals(method) || "HEAD".equals(method))
                && path.matches("/[a-zA-Z0-9]+")
                && !"/whoami".equals(path)) {

            endpoint = "redirect";
            limit = redirectLimit;

        } else {

            filterChain.doFilter(request, response);
            return;
        }

        String clientIp = request.getHeader("X-Real-IP");

        if (clientIp == null || clientIp.isBlank()) {
            clientIp = request.getRemoteAddr();
        }

        RateLimitService.RateLimitResult result =
                rateLimitService.check(clientIp, endpoint, limit);

        if (!result.allowed()) {

            response.setStatus(429);

            response.setHeader(
                    "Retry-After",
                    String.valueOf(result.retryAfter())
            );

            response.setContentType("application/json");

            response.getWriter().write(
                    "{\"status\":429,\"error\":\"Too Many Requests\"}"
            );

            return;
        }

        filterChain.doFilter(request, response);
    }
}