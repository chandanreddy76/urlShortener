package com.chandan.urlshortner;

import java.net.URI;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class UrlController {

    private final UrlService urlService;

    @Value("${app.base-url}")
    private String baseUrl;

    public UrlController(UrlService urlService) {
        this.urlService = urlService;
    }

    public record ShortenRequest(String url) {}

    public record ShortenResponse(String shortUrl) {}

    @PostMapping("/shorten")
    public ShortenResponse shorten(@RequestBody ShortenRequest request) {

        String code = urlService.shorten(request.url());

        return new ShortenResponse(baseUrl + "/" + code);
    }

    @GetMapping("/{code}")
    public ResponseEntity<Void> redirect(@PathVariable("code") String code) {

        String originalUrl = urlService.getOriginalUrl(code);

        return ResponseEntity.status(HttpStatus.FOUND)
                .location(URI.create(originalUrl))
                .build();
    }

    @GetMapping("/whoami")
    public String whoami() {
        return System.getenv().getOrDefault("HOSTNAME", "local");
    }
}