from keevee import Connection

db = Connection("127.0.0.1", 6371)
base_value = 0x00
ranges = 1_000_000

for i in range(ranges):
    db.set(f"data:{i}", base_value + i)
