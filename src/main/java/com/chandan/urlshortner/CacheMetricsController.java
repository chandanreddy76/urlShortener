package com.chandan.urlshortner;

import java.util.Map;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class CacheMetricsController {

    private final CacheMetrics cacheMetrics;

    @Value("${app.cache.stampede-protection:false}")
    private boolean stampedeProtection;

    public CacheMetricsController(CacheMetrics cacheMetrics) {
        this.cacheMetrics = cacheMetrics;
    }

    @GetMapping("/internal/cache-metrics")
    public Map<String, Object> getMetrics() {

        return Map.of(
            "instance", System.getenv()
                    .getOrDefault("HOSTNAME", "local"),

            "stampedeProtection", stampedeProtection,

            "metrics", cacheMetrics.snapshot()
        );
    }
}