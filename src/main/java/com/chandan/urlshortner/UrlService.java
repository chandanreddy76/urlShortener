package com.chandan.urlshortner;

import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

@Service
public class UrlService {

    private final ShardedUrlRepository shardedRepository;
    private final GlobalIdGenerator globalIdGenerator;

    public UrlService(
            ShardedUrlRepository shardedRepository,
            GlobalIdGenerator globalIdGenerator) {

        this.shardedRepository = shardedRepository;
        this.globalIdGenerator = globalIdGenerator;
    }

    public String shorten(String originalUrl) {

        // Step 1: Generate globally unique ID
        long id = globalIdGenerator.nextId();

        // Step 2: Convert ID into Base62
        String code = Base62.encode(id);

        // Step 3: Save into the correct shard
        shardedRepository.save(id, code, originalUrl);

        // Step 4: Return the short code
        return code;
    }

    public String getOriginalUrl(String shortUrl) {

        return shardedRepository.findByShortUrl(shortUrl)
                .orElseThrow(() ->
                    new ResponseStatusException(
                        HttpStatus.NOT_FOUND,
                        "URL not found"
                    )
                );
    }
}