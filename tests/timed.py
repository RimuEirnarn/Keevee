from timeit import timeit

from keevee.client.connection import Connection

db = Connection("127.0.0.1", 6371)
REPEAT = 1_000_000


def write():
    db.set("data:1", "1")


def read():
    db.get("data:1")


print("Benchmark: write")
total_write = timeit(write, number=REPEAT)
print("Benchmark: read")
total_read = timeit(read, number=REPEAT)

print(f"Average time for write: {total_write/REPEAT:.7f}s (of total {total_write:.5f})")
print(f"Average time for read: {total_read/REPEAT:.7f}s (of total {total_read:.5f})")
