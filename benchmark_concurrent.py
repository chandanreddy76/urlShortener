import mysql.connector
import redis
import time
import random
import statistics
import math

from getpass import getpass
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

REQUESTS = 10000
WORKERS = [1, 5, 10, 25, 50]

password = getpass("Enter MySQL password: ")

random.seed(42)

keys = [
    f"code{random.randint(1, 1000000)}"
    for _ in range(REQUESTS)
]


def worker(database, assigned_keys, barrier):

    conn = None
    cursor = None
    latencies = []
    successful = 0

    try:
        if database == "MySQL":
            conn = mysql.connector.connect(
                host="127.0.0.1",
                port=3307,
                user="urluser",
                password=password,
                database="urlshortener",
                autocommit=True
            )

            cursor = conn.cursor()

            def read(key):
                cursor.execute(
                    "SELECT original_url "
                    "FROM indexing_experiment "
                    "WHERE short_code = %s",
                    (key,)
                )

                row = cursor.fetchone()
                return row[0] if row else None

        else:
            conn = redis.Redis(
                host="127.0.0.1",
                port=6379,
                decode_responses=True
            )

            conn.ping()

            def read(key):
                return conn.get(key)

        # Warm up each connection
        for key in assigned_keys[:20]:
            read(key)

        # Wait until all workers are ready
        barrier.wait(timeout=120)

        start_time = time.perf_counter()

        for key in assigned_keys:

            start = time.perf_counter()
            result = read(key)
            end = time.perf_counter()

            latencies.append(
                (end - start) * 1000
            )

            expected = (
                "https://example.com/page/" + key[4:]
            )

            if result == expected:
                successful += 1

        finish_time = time.perf_counter()

        return (
            latencies,
            successful,
            start_time,
            finish_time
        )

    except Exception:
        barrier.abort()
        raise

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None:
            conn.close()


def benchmark(database, workers):

    print(
        f"\n{database} | Workers: {workers}",
        flush=True
    )

    batches = [
        keys[i::workers]
        for i in range(workers)
    ]

    barrier = Barrier(workers)

    with ThreadPoolExecutor(
        max_workers=workers
    ) as executor:

        futures = [
            executor.submit(
                worker, database, batch, barrier
            )
            for batch in batches
        ]

        results = [
            future.result()
            for future in futures
        ]

    latencies = []
    successful = 0

    for result in results:
        latencies.extend(result[0])
        successful += result[1]

    total_time = (
        max(r[3] for r in results)
        - min(r[2] for r in results)
    )

    latencies.sort()

    avg = statistics.mean(latencies)

    p95 = latencies[
        math.ceil(0.95 * len(latencies)) - 1
    ]

    throughput = REQUESTS / total_time

    print(f"Successful reads: {successful}")
    print(f"Total time: {total_time:.4f} s")
    print(f"Average latency: {avg:.4f} ms")
    print(f"P95 latency: {p95:.4f} ms")
    print(f"Throughput: {throughput:.2f} req/s")

    if successful != REQUESTS:
        raise RuntimeError("Incorrect or missing records")

    return throughput


for workers in WORKERS:

    mysql_rate = benchmark("MySQL", workers)
    redis_rate = benchmark("Redis", workers)

    print(
        f"\nRedis throughput speedup: "
        f"{redis_rate / mysql_rate:.2f}x"
    )

print("\nAll benchmarks completed.")