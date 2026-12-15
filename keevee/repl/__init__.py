from argparse import ArgumentParser
from typing import Any, Iterable

import keevee
from keevee.repl.interface import repl


def parse_args(argv: Iterable[str] | None = None) -> Any:
    parser = ArgumentParser("KeeveeREPL", description="REPL for Keevee")
    parser.add_argument(
        "-H", "--host", default="127.0.0.1", help="Keevee server hostname"
    )
    parser.add_argument(
        "-p", "--port", default=6371, type=int, help="Keevee server port"
    )
    parser.add_argument(
        "-v", "--version", action="version", version=f"%(prog)s {keevee.__version__}"
    )
    parser.add_argument("-I", "--importfile", help="Read and import the file")
    return parser.parse_args(argv)


def repl_cli():
    args = parse_args()
    repl(args.host, args.port, args.importfile)
