import mysql.connector
import time
from getpass import getpass
from shard_router import get_shard

BATCH_SIZE = 5000
TOTAL_RECORDS = 1_000_000

reader_password = getpass("Benchmark reader password: ")
shard_password = getpass("DB_PASSWORD from .env: ")


def connect(port, user, password):
    return mysql.connector.connect(
        host="127.0.0.1",
        port=port,
        user=user,
        password=password,
        database="urlshortener"
    )


source = connect(3307, "benchmark_reader", reader_password)
shard0 = connect(3309, "urluser", shard_password)
shard1 = connect(3310, "urluser", shard_password)

source_cursor = source.cursor()
shard0_cursor = shard0.cursor()
shard1_cursor = shard1.cursor()

cursors = [shard0_cursor, shard1_cursor]
connections = [shard0, shard1]

counts = [0, 0]
processed = 0

insert_query = """
INSERT INTO indexing_experiment
(id, short_code, original_url)
VALUES (%s, %s, %s)
"""

try:
    # Verify database identities
    for cursor, expected_id in [
        (source_cursor, 1),
        (shard0_cursor, 3),
        (shard1_cursor, 4)
    ]:
        cursor.execute("SELECT @@server_id")
        assert cursor.fetchone()[0] == expected_id

    # Verify original dataset
    source_cursor.execute(
        "SELECT COUNT(*) FROM indexing_experiment"
    )

    assert source_cursor.fetchone()[0] == TOTAL_RECORDS

    # Ensure both destination tables are empty
    for cursor in cursors:
        cursor.execute(
            "SELECT COUNT(*) FROM indexing_experiment"
        )

        if cursor.fetchone()[0] != 0:
            raise RuntimeError("Shard is not empty. Migration stopped.")

    start = time.perf_counter()

    source_cursor.execute("""
        SELECT id, short_code, original_url
        FROM indexing_experiment
        ORDER BY id
    """)

    while True:
        rows = source_cursor.fetchmany(BATCH_SIZE)

        if not rows:
            break

        batches = [[], []]

        for row in rows:
            short_code = row[1]
            shard_id = get_shard(short_code)
            batches[shard_id].append(row)

        for shard_id in range(2):
            if batches[shard_id]:
                cursors[shard_id].executemany(
                    insert_query,
                    batches[shard_id]
                )

                connections[shard_id].commit()

                counts[shard_id] += len(batches[shard_id])

        processed += len(rows)

        if processed % 50000 == 0:
            print(f"Processed: {processed:,} / {TOTAL_RECORDS:,}")

    elapsed = time.perf_counter() - start

    print("\n--- Migration Results ---")
    print(f"Shard 0: {counts[0]:,}")
    print(f"Shard 1: {counts[1]:,}")
    print(f"Total: {sum(counts):,}")
    print(f"Time: {elapsed:.2f} seconds")
    print(f"Throughput: {processed / elapsed:.2f} rows/sec")

    assert processed == TOTAL_RECORDS

finally:
    source.close()
    shard0.close()
    shard1.close()