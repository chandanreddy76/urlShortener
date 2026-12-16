import mysql.connector
import zlib
import time
from getpass import getpass

password = getpass("Enter MySQL urluser password: ")


def connect(port):
    return mysql.connector.connect(
        host="127.0.0.1",
        port=port,
        user="urluser",
        password=password,
        database="urlshortener"
    )


def get_shard(short_url):
    return zlib.crc32(short_url.encode("utf-8")) % 2


connections = []

try:
    primary = connect(3307)
    connections.append(primary)

    shard0 = connect(3309)
    connections.append(shard0)

    shard1 = connect(3310)
    connections.append(shard1)

    source = primary.cursor()
    targets = [shard0.cursor(), shard1.cursor()]

    # Verify database identities
    for conn, expected in zip(connections, [1, 3, 4]):
        cursor = conn.cursor()
        cursor.execute("SELECT @@server_id")
        actual = cursor.fetchone()[0]
        cursor.close()

        if actual != expected:
            raise RuntimeError("Incorrect database server")

    print("Database identities verified")

    # Ensure destination tables are empty
    for i, cursor in enumerate(targets):
        cursor.execute("SELECT COUNT(*) FROM url_mapping")

        if cursor.fetchone()[0] != 0:
            raise RuntimeError(f"Shard {i} is not empty")

    # Read original mappings
    source.execute("""
        SELECT id, short_url, original_url, created_at
        FROM url_mapping
        ORDER BY id
    """)

    rows = source.fetchall()

    print(f"Source records: {len(rows)}")

    batches = [[], []]

    for row in rows:
        short_url = row[1]

        if not short_url:
            raise RuntimeError("Invalid short code")

        shard = get_shard(short_url)
        batches[shard].append(row)

    print(f"Expected Shard 0: {len(batches[0])}")
    print(f"Expected Shard 1: {len(batches[1])}")

    insert_sql = """
        INSERT INTO url_mapping
        (id, short_url, original_url, created_at)
        VALUES (%s, %s, %s, %s)
    """

    start = time.perf_counter()

    for i in range(2):
        if batches[i]:
            targets[i].executemany(
                insert_sql, batches[i]
            )

    # Verify every field before committing
    for i, cursor in enumerate(targets):
        cursor.execute("""
            SELECT id, short_url, original_url, created_at
            FROM url_mapping
            ORDER BY id
        """)

        actual = cursor.fetchall()

        if actual != batches[i]:
            raise RuntimeError(
                f"Shard {i} verification failed"
            )

        print(f"Shard {i}: All records verified")

    shard0.commit()
    shard1.commit()

    elapsed = time.perf_counter() - start

    print("\nMigration successful")
    print(f"Shard 0: {len(batches[0])} records")
    print(f"Shard 1: {len(batches[1])} records")
    print(f"Total: {len(rows)} records")
    print(f"Time: {elapsed:.4f} seconds")

except Exception:
    for conn in connections:
        conn.rollback()

    print("Migration failed. Inspect both shards before retrying.")
    raise

finally:
    for conn in connections:
        conn.close()