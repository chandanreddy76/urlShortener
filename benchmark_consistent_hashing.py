import zlib
import time
from collections import Counter
from consistent_hashing import ConsistentHashRing

TOTAL_RECORDS = 1000000
VIRTUAL_NODE_COUNTS = [1, 10, 100, 256]


def benchmark_modulo():

    moved = 0

    for i in range(1, TOTAL_RECORDS + 1):

        key = f"code{i}"
        hash_value = zlib.crc32(key.encode("utf-8"))

        old_shard = hash_value % 2
        new_shard = hash_value % 3

        if old_shard != new_shard:
            moved += 1

    print("\n--- Modulo Hashing ---")
    print(f"Records moved: {moved:,}")
    print(f"Percentage moved: {moved / TOTAL_RECORDS * 100:.2f}%")


def benchmark_consistent(virtual_nodes):

    start = time.perf_counter()

    ring = ConsistentHashRing(
        virtual_nodes=virtual_nodes
    )

    ring.add_node("shard0")
    ring.add_node("shard1")

    before = [
        ring.get_node(f"code{i}")
        for i in range(1, TOTAL_RECORDS + 1)
    ]

    ring.add_node("shard2")

    after = [
        ring.get_node(f"code{i}")
        for i in range(1, TOTAL_RECORDS + 1)
    ]

    moved = 0
    unnecessary_moves = 0

    for old, new in zip(before, after):

        if old != new:
            moved += 1

            if new != "shard2":
                unnecessary_moves += 1

    distribution = Counter(after)

    # Test removing the newly added shard

    ring.remove_node("shard2")

    restored = 0
    removal_moved = 0

    for i in range(1, TOTAL_RECORDS + 1):

        node = ring.get_node(f"code{i}")

        if node == before[i - 1]:
            restored += 1

        if node != after[i - 1]:
            removal_moved += 1

    elapsed = time.perf_counter() - start

    print(f"\n--- Virtual Nodes: {virtual_nodes} ---")

    print("Before adding shard:")
    print(dict(Counter(before)))

    print("After adding shard:")

    for shard in ["shard0", "shard1", "shard2"]:

        count = distribution[shard]
        percentage = count / TOTAL_RECORDS * 100

        print(
            f"{shard}: {count:,} "
            f"({percentage:.2f}%)"
        )

    print(f"Records moved: {moved:,}")
    print(f"Records unchanged: {TOTAL_RECORDS - moved:,}")

    print(
        f"Percentage moved: "
        f"{moved / TOTAL_RECORDS * 100:.2f}%"
    )

    print(f"Unnecessary movements: {unnecessary_moves:,}")
    print(f"Records moved on removal: {removal_moved:,}")
    print(f"Original mappings restored: {restored:,}")

    assert unnecessary_moves == 0
    assert restored == TOTAL_RECORDS
    assert moved == distribution["shard2"]
    assert removal_moved == moved

    print("Integrity tests: PASSED")
    print(f"Execution time: {elapsed:.2f} seconds")


if __name__ == "__main__":

    print(f"Total records: {TOTAL_RECORDS:,}")

    benchmark_modulo()

    for count in VIRTUAL_NODE_COUNTS:
        benchmark_consistent(count)