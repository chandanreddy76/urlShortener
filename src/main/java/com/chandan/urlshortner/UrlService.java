package com.chandan.urlshortner;

import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

@Service
public class UrlService {

    private final UrlRepository urlRepository;

    public UrlService(UrlRepository urlRepository) {
        this.urlRepository = urlRepository;
    }

    @Transactional
    public String shorten(String originalUrl) {

        UrlMapping mapping = new UrlMapping();

        mapping.setOriginalUrl(originalUrl);

        mapping = urlRepository.save(mapping);

        String code = Base62.encode(mapping.getId());

        mapping.setShortUrl(code);

        urlRepository.save(mapping);

        return code;
    }

    public String getOriginalUrl(String shortUrl) {

        return urlRepository.findByShortUrl(shortUrl)
                .map(UrlMapping::getOriginalUrl)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "URL not found"));
    }
}