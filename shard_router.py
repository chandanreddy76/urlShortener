import zlib

SHARD_COUNT = 2

SHARD_PORTS = {
    0: 3309,
    1: 3310
}


def get_shard(short_code):
    hash_value = zlib.crc32(short_code.encode("utf-8"))
    return hash_value % SHARD_COUNT


def get_shard_port(short_code):
    shard_id = get_shard(short_code)
    return SHARD_PORTS[shard_id]


if __name__ == "__main__":
    for i in range(1, 11):
        short_code = f"code{i}"
        hash_value = zlib.crc32(short_code.encode("utf-8"))
        shard_id = get_shard(short_code)
        port = get_shard_port(short_code)

        print(
            f"{short_code} | Hash: {hash_value} | "
            f"Shard: {shard_id} | Port: {port}"
        )