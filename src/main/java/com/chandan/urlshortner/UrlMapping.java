package com.chandan.urlshortner;

import java.time.LocalDateTime;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import lombok.Data;

@Entity
@Data
public class UrlMapping {
    @Id 
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(unique = true, columnDefinition = "varchar(255) character set utf8mb4 collate utf8mb4_bin")
    private String shortUrl;    

    @Column(nullable = false, length = 2048)
    private String originalUrl;

    
    private LocalDateTime createdAt = LocalDateTime.now();    
}
