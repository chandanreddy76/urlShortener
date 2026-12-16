import zlib
from collections import Counter

TOTAL_RECORDS = 1000000

OLD_SHARDS = 2
NEW_SHARDS = 3

old_distribution = Counter()
new_distribution = Counter()
movements = Counter()

moved = 0
unchanged = 0

for i in range(1, TOTAL_RECORDS + 1):

    short_code = f"code{i}"

    hash_value = zlib.crc32(
        short_code.encode("utf-8")
    )

    old_shard = hash_value % OLD_SHARDS
    new_shard = hash_value % NEW_SHARDS

    old_distribution[old_shard] += 1
    new_distribution[new_shard] += 1

    if old_shard != new_shard:
        moved += 1
        movements[(old_shard, new_shard)] += 1
    else:
        unchanged += 1


print("\n--- Original Distribution ---")

for shard, count in sorted(old_distribution.items()):
    print(f"Shard {shard}: {count:,}")


print("\n--- New Distribution ---")

for shard, count in sorted(new_distribution.items()):
    print(f"Shard {shard}: {count:,}")


print("\n--- Record Movements ---")

for (source, target), count in sorted(movements.items()):
    print(f"Shard {source} -> Shard {target}: {count:,}")


print("\n--- Rebalancing Results ---")

print(f"Total records: {TOTAL_RECORDS:,}")
print(f"Records moved: {moved:,}")
print(f"Records unchanged: {unchanged:,}")

percentage = moved / TOTAL_RECORDS * 100

print(f"Percentage moved: {percentage:.2f}%")
print(f"Percentage unchanged: {100 - percentage:.2f}%")