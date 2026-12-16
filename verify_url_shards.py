import mysql.connector
import zlib
from getpass import getpass

password = getpass("Enter MySQL urluser password: ")

ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def base62(num):
    if num == 0:
        return "0"

    result = ""

    while num > 0:
        result = ALPHABET[num % 62] + result
        num //= 62

    return result


all_ids = set()
all_codes = set()
test_ids = set()
test_urls = set()

duplicate_ids = 0
duplicate_codes = 0
misplaced_records = 0
invalid_codes = 0
total = 0
test_count = 0

for shard, port in enumerate([3309, 3310]):

    conn = mysql.connector.connect(
        host="127.0.0.1",
        port=port,
        user="urluser",
        password=password,
        database="urlshortener"
    )

    cursor = conn.cursor()

    cursor.execute("SELECT @@server_id")
    assert cursor.fetchone()[0] == shard + 3

    cursor.execute("""
        SELECT id, short_url, original_url
        FROM url_mapping
    """)

    rows = cursor.fetchall()

    print(f"Shard {shard}: {len(rows)} records")

    for id, code, url in rows:

        total += 1

        if id in all_ids:
            duplicate_ids += 1

        if code in all_codes:
            duplicate_codes += 1

        all_ids.add(id)
        all_codes.add(code)

        expected_shard = zlib.crc32(
            code.encode("utf-8")
        ) % 2

        if expected_shard != shard:
            misplaced_records += 1

        if base62(id) != code:
            invalid_codes += 1

        if url.startswith(
            "https://example.com/shard-test-203/"
        ):
            test_count += 1
            test_ids.add(id)
            test_urls.add(url)

    cursor.close()
    conn.close()

expected_urls = {
    f"https://example.com/shard-test-203/{i}"
    for i in range(1000)
}

print("\n--- Global Verification ---")
print("Total records:", total)
print("Unique IDs:", len(all_ids))
print("Unique short codes:", len(all_codes))
print("Duplicate IDs:", duplicate_ids)
print("Duplicate codes:", duplicate_codes)
print("Misplaced records:", misplaced_records)
print("Invalid Base62 codes:", invalid_codes)
print("Concurrent test records:", test_count)
print("Missing test IDs:", len(set(range(204, 1204)) - test_ids))
print("Missing test URLs:", len(expected_urls - test_urls))

if (
    total == 1148
    and duplicate_ids == 0
    and duplicate_codes == 0
    and misplaced_records == 0
    and invalid_codes == 0
    and test_count == 1000
    and test_ids == set(range(204, 1204))
    and test_urls == expected_urls
):
    print("\nALL INTEGRITY CHECKS PASSED")
else:
    raise RuntimeError("Integrity verification failed")