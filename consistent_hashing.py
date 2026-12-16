import hashlib
import bisect
from collections import Counter


class ConsistentHashRing:

    def __init__(self, virtual_nodes=100):
        self.virtual_nodes = virtual_nodes
        self.ring = {}
        self.positions = []
        self.nodes = set()

    def hash_value(self, key):
        return int(
            hashlib.md5(key.encode("utf-8")).hexdigest(),
            16
        )

    def add_node(self, node):

        if node in self.nodes:
            return

        positions = [
            self.hash_value(f"{node}:{i}")
            for i in range(self.virtual_nodes)
        ]

        if (len(set(positions)) != len(positions)
                or any(p in self.ring for p in positions)):
            raise ValueError("Hash collision detected")

        for position in positions:
            self.ring[position] = node
            bisect.insort(self.positions, position)

        self.nodes.add(node)

    def remove_node(self, node):

        if node not in self.nodes:
            return

        for i in range(self.virtual_nodes):

            virtual_node = f"{node}:{i}"
            position = self.hash_value(virtual_node)

            del self.ring[position]
            self.positions.remove(position)

        self.nodes.remove(node)

    def get_node(self, key):

        if not self.positions:
            return None

        position = self.hash_value(key)

        index = bisect.bisect_left(
            self.positions, position
        )

        if index == len(self.positions):
            index = 0

        return self.ring[self.positions[index]]


if __name__ == "__main__":

    ring = ConsistentHashRing(virtual_nodes=100)

    ring.add_node("shard0")
    ring.add_node("shard1")

    keys = [f"code{i}" for i in range(1, 10001)]

    before = {
        key: ring.get_node(key)
        for key in keys
    }

    print("--- Before Adding Shard 2 ---")
    print(dict(Counter(before.values())))

    ring.add_node("shard2")

    after = {
        key: ring.get_node(key)
        for key in keys
    }

    print("\n--- After Adding Shard 2 ---")
    print(dict(Counter(after.values())))

    moved = sum(
        before[key] != after[key]
        for key in keys
    )

    print("\n--- Results ---")
    print(f"Total keys: {len(keys)}")
    print(f"Moved keys: {moved}")
    print(f"Unchanged keys: {len(keys) - moved}")
    print(f"Percentage moved: {moved / len(keys) * 100:.2f}%")