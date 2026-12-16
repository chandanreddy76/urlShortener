import mysql.connector
import random
import time
import statistics
import math

from getpass import getpass
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

PASSWORD = getpass("Enter benchmark_reader password: ")

PRIMARY_PORT = 3307
REPLICA_PORT = 3308

TOTAL_REQUESTS = 10000
WORKER_COUNTS = [2, 5, 10, 25, 50]

random.seed(42)
keys = [
    random.randint(1, 1000000)
    for _ in range(TOTAL_REQUESTS)
]


def connect(port):
    return mysql.connector.connect(
        host="127.0.0.1",
        port=port,
        user="benchmark_reader",
        password=PASSWORD,
        database="urlshortener",
        autocommit=True
    )


def verify_database(port, expected_id):
    conn = connect(port)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT @@server_id")
        server_id = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM indexing_experiment"
        )
        count = cursor.fetchone()[0]

        assert server_id == expected_id
        assert count == 1000000

        cursor.execute(
            "SHOW INDEX FROM indexing_experiment"
        )
        indexes = cursor.fetchall()

        assert any(
            row[2] == "idx_short_code"
            and row[4] == "short_code"
            for row in indexes
        ), "Required index missing"

        print(
            f"Server {server_id}: "
            f"{count} records, index verified"
        )

    finally:
        cursor.close()
        conn.close()


def worker(port, assigned_keys, barrier):
    conn = connect(port)
    cursor = conn.cursor()

    latencies = []
    successful = 0

    query = """
        SELECT original_url
        FROM indexing_experiment
        WHERE short_code = %s
    """

    try:
        # Warm-up requests
        for key in assigned_keys[:20]:
            cursor.execute(query, (f"code{key}",))
            cursor.fetchone()

        barrier.wait(timeout=120)

        start_time = time.perf_counter()

        for key in assigned_keys:
            start = time.perf_counter()

            cursor.execute(query, (f"code{key}",))
            result = cursor.fetchone()

            end = time.perf_counter()

            latencies.append((end - start) * 1000)

            expected = f"https://example.com/page/{key}"

            if result and result[0] == expected:
                successful += 1

        end_time = time.perf_counter()

        return latencies, successful, start_time, end_time

    finally:
        cursor.close()
        conn.close()


def benchmark(mode, workers):
    barrier = Barrier(workers)

    all_latencies = []
    total_successful = 0
    starts = []
    ends = []

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = []

        for i in range(workers):

            if mode == "Primary":
                port = PRIMARY_PORT

            elif mode == "Replica":
                port = REPLICA_PORT

            else:
                port = (
                    PRIMARY_PORT if i % 2 == 0
                    else REPLICA_PORT
                )

            assigned_keys = keys[i::workers]

            futures.append(
                executor.submit(
                    worker,
                    port,
                    assigned_keys,
                    barrier
                )
            )

        for future in futures:
            latencies, successful, start, end = future.result()

            all_latencies.extend(latencies)
            total_successful += successful
            starts.append(start)
            ends.append(end)

    elapsed = max(ends) - min(starts)

    sorted_latencies = sorted(all_latencies)

    p95_index = math.ceil(
        0.95 * len(sorted_latencies)
    ) - 1

    print(f"\nMode: {mode}")
    print(f"Workers: {workers}")
    print(f"Successful: {total_successful}/{TOTAL_REQUESTS}")
    print(f"Total time: {elapsed:.4f} seconds")
    print(f"Average: {statistics.mean(all_latencies):.4f} ms")
    print(f"Median: {statistics.median(all_latencies):.4f} ms")
    print(f"P95: {sorted_latencies[p95_index]:.4f} ms")
    print(f"Throughput: {TOTAL_REQUESTS / elapsed:.2f} req/s")


print("\nVerifying databases...")

verify_database(PRIMARY_PORT, 1)
verify_database(REPLICA_PORT, 2)

for workers in WORKER_COUNTS:

    print("\n" + "=" * 50)
    print(f"TESTING WITH {workers} WORKERS")
    print("=" * 50)

    benchmark("Primary", workers)
    benchmark("Replica", workers)
    benchmark("Distributed", workers)

print("\nAll benchmarks completed.")