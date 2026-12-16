package com.chandan.urlshortner;

import java.nio.charset.StandardCharsets;
import java.util.zip.CRC32;

import org.springframework.stereotype.Component;

@Component
public class ShardRouter {

    private static final int SHARD_COUNT = 2;

    public int getShard(String shortCode) {

        CRC32 crc = new CRC32();

        crc.update(
            shortCode.getBytes(StandardCharsets.UTF_8)
        );

        long hash = crc.getValue();

        return (int) (hash % SHARD_COUNT);
    }

    public static void main(String[] args) {

        ShardRouter router = new ShardRouter();

        for (int i = 1; i <= 10; i++) {

            String code = "code" + i;

            System.out.println(
                code + " -> Shard " + router.getShard(code)
            );
        }
    }
}