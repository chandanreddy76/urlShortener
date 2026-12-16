import mysql.connector
from getpass import getpass
from shard_router import get_shard, get_shard_port

password = getpass("DB_PASSWORD from .env: ")


def get_connection(short_code):
    port = get_shard_port(short_code)

    return mysql.connector.connect(
        host="127.0.0.1",
        port=port,
        user="urluser",
        password=password,
        database="urlshortener"
    )


def initialize_tables():
    for port in [3309, 3310]:
        connection = mysql.connector.connect(
            host="127.0.0.1",
            port=port,
            user="urluser",
            password=password,
            database="urlshortener"
        )

        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS routing_experiment (
                short_code VARCHAR(20)
                    COLLATE utf8mb4_bin PRIMARY KEY,
                original_url VARCHAR(2048) NOT NULL
            ) DEFAULT CHARACTER SET utf8mb4
        """)

        connection.commit()
        cursor.close()
        connection.close()


def read_url(short_code, experimental=False):
    shard_id = get_shard(short_code)
    connection = get_connection(short_code)
    cursor = connection.cursor()

    table = (
        "routing_experiment"
        if experimental
        else "indexing_experiment"
    )

    try:
        cursor.execute(
            f"SELECT original_url FROM {table} "
            "WHERE short_code = %s",
            (short_code,)
        )

        result = cursor.fetchone()

        print(f"READ | {short_code} | Shard {shard_id}")

        return result[0] if result else None

    finally:
        cursor.close()
        connection.close()


def write_url(short_code, original_url):
    shard_id = get_shard(short_code)
    connection = get_connection(short_code)
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO routing_experiment
                (short_code, original_url)
            VALUES (%s, %s) AS new
            ON DUPLICATE KEY UPDATE
                original_url = new.original_url
        """, (short_code, original_url))

        connection.commit()

        print(f"WRITE | {short_code} | Shard {shard_id}")

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    initialize_tables()

    print("\n--- Existing Record Tests ---")

    for code in ["code1", "code4", "code5", "code8"]:
        result = read_url(code)
        print("Result:", result)

        assert result == (
            f"https://example.com/page/{code[4:]}"
        )

    print("\n--- Write Tests ---")

    write_url("code1", "https://www.google.com")
    write_url("code4", "https://www.github.com")

    print("\n--- Read After Write Tests ---")

    result1 = read_url("code1", experimental=True)
    result2 = read_url("code4", experimental=True)

    print(result1)
    print(result2)

    assert result1 == "https://www.google.com"
    assert result2 == "https://www.github.com"

    print("\n--- Unknown Record Test ---")

    result = read_url("unknown123", experimental=True)
    print("Result:", result)

    assert result is None

    print("\nAll routing tests passed!")