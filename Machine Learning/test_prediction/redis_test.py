# import redis

# # Connect to Redis
# client = redis.Redis(host='localhost', port=6379, decode_responses=True)
# cache_key = "user:42:profile"
# hash_key = "user:42"

# client.set("bike:1", "Deimos")

# client.hset(hash_key, mapping={"name": "John", "email": "john@example.com"})

# value = client.get("bike:1")
# print(f"bike:1 = {value}")

# cached_name = client.hget(hash_key, "name")
# print(f"cached_name = {cached_name}")

# cached_value = client.get(cache_key)
# if cached_value:
#     print(f"Cache hit: {cached_value}")
# else:
#     print("Cache miss: fetching from DB...")

#     # Simulate DB fetch
#     value_from_db = "John Doe"

#     # Cache the result for 60 seconds
#     client.setex(cache_key, 60, value_from_db)
#     print(f"Cached: {value_from_db}")

import sqlite3

conn = sqlite3.connect("users.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    page TEXT,
    token TEXT
)
""")

users = [
    ("alice", "dashboard1", None),
    ("bob", "report2", None),
    ("charlie", "analytics", None),
]

cur.executemany("INSERT OR IGNORE INTO users (username, page, token) VALUES (?, ?, ?)", users)
conn.commit()
conn.close()

print("DB initialized with dummy users.")
