import mysql.connector
import redis
import time
import random
import statistics
import math
from getpass import getpass

# Benchmark configuration
REQUESTS = 10000
WARMUP = 1000

# Generate identical random keys for both databases
random.seed(42)

keys = [
    f"code{random.randint(1, 1000000)}"
    for _ in range(REQUESTS + WARMUP)
]

# MySQL connection
mysql_conn = mysql.connector.connect(
    host="127.0.0.1",
    port=3307,
    user="urluser",
    password=getpass("Enter MySQL password: "),
    database="urlshortener",
    autocommit=True
)

cursor = mysql_conn.cursor()

# Redis connection
redis_conn = redis.Redis(
    host="127.0.0.1",
    port=6379,
    decode_responses=True
)

# MySQL read operation
def mysql_read(key):
    cursor.execute(
        "SELECT original_url FROM indexing_experiment "
        "WHERE short_code = %s",
        (key,)
    )
    result = cursor.fetchone()
    return result[0] if result else None

# Redis read operation
def redis_read(key):
    return redis_conn.get(key)

# Common benchmark function
def benchmark(name, read_function):

    print(f"\nBenchmarking {name}...")

    # Warm-up
    for key in keys[:WARMUP]:
        read_function(key)

    latencies = []
    successful = 0

    total_start = time.perf_counter()

    for key in keys[WARMUP:]:

        start = time.perf_counter()
        result = read_function(key)
        end = time.perf_counter()

        latencies.append((end - start) * 1000)

        expected = (
            "https://example.com/page/" + key[4:]
        )

        if result == expected:
            successful += 1

    total_time = time.perf_counter() - total_start

    sorted_latencies = sorted(latencies)

    p95 = sorted_latencies[
        math.ceil(0.95 * len(latencies)) - 1
    ]

    avg = statistics.mean(latencies)

    print(f"Total requests: {REQUESTS}")
    print(f"Successful reads: {successful}")
    print(f"Total time: {total_time:.4f} seconds")
    print(f"Average latency: {avg:.4f} ms")
    print(f"Median latency: {statistics.median(latencies):.4f} ms")
    print(f"P95 latency: {p95:.4f} ms")
    print(f"Throughput: {REQUESTS / total_time:.2f} req/sec")

    if successful != REQUESTS:
        raise RuntimeError(f"{name}: missing or incorrect records")

    return avg, total_time

# Verify connectivity and dataset
try:
    redis_conn.ping()

    cursor.execute("SELECT COUNT(*) FROM indexing_experiment")

    if cursor.fetchone()[0] != 1000000:
        raise RuntimeError("MySQL dataset is incomplete")

    if redis_conn.dbsize() != 1000000:
        raise RuntimeError("Redis dataset count is incorrect")

    # Run benchmarks
    mysql_avg, mysql_time = benchmark("MySQL", mysql_read)
    redis_avg, redis_time = benchmark("Redis", redis_read)

    # Final comparison
    print("\n===== FINAL COMPARISON =====")

    print(f"Latency speedup: {mysql_avg / redis_avg:.2f}x")

    print(
        f"Latency reduction: "
        f"{(1 - redis_avg / mysql_avg) * 100:.2f}%"
    )

    print(f"Throughput speedup: {mysql_time / redis_time:.2f}x")

finally:
    cursor.close()
    mysql_conn.close()
    redis_conn.close()