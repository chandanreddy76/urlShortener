import hashlib
import json
import mysql.connector
from getpass import getpass
from shard_router import get_shard

reader_password = getpass("Benchmark reader password: ")
shard_password = getpass("DB_PASSWORD from .env: ")


def calculate_checksums(port, user, password,
                        expected_id, partition=False):

    connection = mysql.connector.connect(
        host="127.0.0.1",
        port=port,
        user=user,
        password=password,
        database="urlshortener"
    )

    cursor = connection.cursor()

    try:
        cursor.execute("SELECT @@server_id")

        if cursor.fetchone()[0] != expected_id:
            raise RuntimeError("Incorrect database server")

        cursor.execute("""
            SELECT id, short_code, original_url
            FROM indexing_experiment
            ORDER BY id
        """)

        hashes = [hashlib.sha256(), hashlib.sha256()]
        counts = [0, 0]

        while True:
            rows = cursor.fetchmany(5000)

            if not rows:
                break

            for row in rows:
                shard_id = get_shard(row[1]) if partition else 0

                data = json.dumps(row).encode("utf-8") + b"\n"

                hashes[shard_id].update(data)
                counts[shard_id] += 1

        return [
            (counts[i], hashes[i].hexdigest())
            for i in range(2)
        ]

    finally:
        connection.close()


print("\nVerifying original database...")

expected = calculate_checksums(
    3307, "benchmark_reader", reader_password,
    1, partition=True
)

print("Verifying Shard 0...")

actual0 = calculate_checksums(
    3309, "urluser", shard_password, 3
)[0]

print("Verifying Shard 1...")

actual1 = calculate_checksums(
    3310, "urluser", shard_password, 4
)[0]

print("\n--- Data Integrity Results ---")

for i, actual in enumerate([actual0, actual1]):
    print(f"\nShard {i}")
    print(f"Expected records: {expected[i][0]:,}")
    print(f"Actual records:   {actual[0]:,}")
    print(f"Expected hash: {expected[i][1]}")
    print(f"Actual hash:   {actual[1]}")

    if expected[i] == actual:
        print("Status: PASSED")
    else:
        print("Status: FAILED")

if expected == [actual0, actual1]:
    print("\nAll records verified successfully!")
else:
    raise RuntimeError("Data integrity verification failed")
