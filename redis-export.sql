SELECT CONCAT(
    CHAR(42), 3, CHAR(13,10),
    CHAR(36), 3, CHAR(13,10),
    'SET', CHAR(13,10),
    CHAR(36), LENGTH(short_code), CHAR(13,10),
    short_code, CHAR(13,10),
    CHAR(36), LENGTH(original_url), CHAR(13,10),
    original_url, CHAR(13)
)
FROM indexing_experiment;