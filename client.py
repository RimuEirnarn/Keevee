from keevee.client.connection import Connection

HOST = "127.0.0.1"
PORT = 6371


def main() -> None:
    db = Connection(HOST, PORT)
    try:
        print(db.execute("SERVERINFO"))
        print(db.ping())
    finally:
        db.close()


if __name__ == "__main__":
    main()
