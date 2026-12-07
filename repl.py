from argparse import ArgumentParser
from typing import Any, Iterable
from keevee.repl import __version__ as repl_version, repl

def parse_args(argv: Iterable[str] | None = None) -> Any:
    parser = ArgumentParser("KeeveeREPL", description="REPL for Keevee")
    parser.add_argument("-H", "--host", default="127.0.0.1", help="Keevee server hostname")
    parser.add_argument("-p", "--port", default=6371, type=int, help="Keevee server port")
    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s {repl_version}")
    return parser.parse_args(argv)


if __name__ == "__main__":
    arguments = parse_args()
    repl(arguments.host, arguments.port)
