import mysql.connector
import random
import time
import statistics
import math

from getpass import getpass
from threading import Barrier
from concurrent.futures import ThreadPoolExecutor
from shard_router import get_shard_port

TOTAL_REQUESTS = 10000
WORKER_COUNTS = [1, 5, 10, 25, 50]

reader_password = getpass("Benchmark reader password: ")
shard_password = getpass("DB_PASSWORD from .env: ")

random.seed(42)

keys = [
    random.randint(1, 1000000)
    for _ in range(TOTAL_REQUESTS)
]


def connect(port):
    primary = port == 3307

    return mysql.connector.connect(
        host="127.0.0.1",
        port=port,
        user="benchmark_reader" if primary else "urluser",
        password=reader_password if primary else shard_password,
        database="urlshortener",
        autocommit=True
    )


def worker(worker_keys, mode, barrier):
    ports = [3307] if mode == "Single" else [3309, 3310]

    connections = {}
    cursors = {}
    latencies = []
    correct = 0

    try:
        for port in ports:
            connections[port] = connect(port)
            cursors[port] = connections[port].cursor()

        def lookup(key):
            code = f"code{key}"

            port = (
                3307 if mode == "Single"
                else get_shard_port(code)
            )

            cursor = cursors[port]

            cursor.execute("""
                SELECT original_url
                FROM indexing_experiment
                WHERE short_code = %s
            """, (code,))

            return cursor.fetchone()

        # Warm-up
        for key in worker_keys[:20]:
            lookup(key)

        barrier.wait(timeout=120)

        start = time.perf_counter()

        for key in worker_keys:
            request_start = time.perf_counter()

            result = lookup(key)

            elapsed = time.perf_counter() - request_start

            latencies.append(elapsed * 1000)

            if result and result[0] == (
                f"https://example.com/page/{key}"
            ):
                correct += 1

        end = time.perf_counter()

        return latencies, correct, start, end

    finally:
        for cursor in cursors.values():
            cursor.close()

        for connection in connections.values():
            connection.close()


def benchmark(mode, workers):
    barrier = Barrier(workers)

    partitions = [
        keys[i::workers]
        for i in range(workers)
    ]

    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [
            executor.submit(
                worker, partition, mode, barrier
            )
            for partition in partitions
        ]

        results = [future.result() for future in futures]

    latencies = []
    correct = 0

    for result in results:
        latencies.extend(result[0])
        correct += result[1]

    start = min(result[2] for result in results)
    end = max(result[3] for result in results)

    elapsed = end - start

    latencies.sort()

    p95 = latencies[
        math.ceil(len(latencies) * 0.95) - 1
    ]

    assert correct == TOTAL_REQUESTS

    throughput = TOTAL_REQUESTS / elapsed

    print(f"\nMode: {mode}")
    print(f"Workers: {workers}")
    print(f"Correct responses: {correct}")
    print(f"Total time: {elapsed:.4f} sec")
    print(f"Average latency: {statistics.mean(latencies):.4f} ms")
    print(f"Median latency: {statistics.median(latencies):.4f} ms")
    print(f"P95 latency: {p95:.4f} ms")
    print(f"Throughput: {throughput:.2f} req/sec")

    return throughput


if __name__ == "__main__":
    for workers in WORKER_COUNTS:
        print("\n" + "=" * 45)

        single = benchmark("Single", workers)
        sharded = benchmark("Sharded", workers)

        print(f"\nSpeedup: {sharded / single:.2f}x")

        improvement = (
            (sharded - single) / single
        ) * 100

        print(f"Throughput improvement: {improvement:.2f}%")

    print("\nAll benchmarks completed successfully!")