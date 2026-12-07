from argparse import ArgumentParser
from typing import Any, Iterable
from keevee.server import start_server, KeeveeServer

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 6371

def main(host: str = DEFAULT_HOST, port: int = DEFAULT_PORT):
    start_server(host, port)

def parse_args(argv: Iterable[str] | None = None) -> Any:
    parser = ArgumentParser("Keevee Server", description="Keevee Server")
    parser.add_argument("-H", "--host", default=DEFAULT_HOST, help="Keevee server hostname")
    parser.add_argument("-p", "--port", default=DEFAULT_PORT, type=int, help="Keevee server port")
    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s {KeeveeServer.__version__}")
    return parser.parse_args(argv)

if __name__ == '__main__':
    args = parse_args()
    main(args.host, args.port)