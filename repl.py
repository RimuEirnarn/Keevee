from argparse import ArgumentParser
from enum import IntEnum
from shlex import split
from typing import Any, Iterable

try:
    import readline  # noqa: F401 - enables command-line editing and history
except ImportError:
    pass

from keevee.error import KeeveeError
from keevee.client.connection import Connection
from keevee.repl import query as query_help

__version__ = "0.0.1"

REPL_COMMANDS = ("exit", "quit", "help", "clear", "history")

class ReturnEnum(IntEnum):
    EXIT = -1
    CONTINUE = 0
    PASS = 1


def setup(host: str, port: int) -> Connection:
    """Connect to a Keevee server and show its connection banner."""
    db = Connection(host, port)
    print(db.execute("SERVERINFO"))
    return db


def format_result(result: Any) -> str:
    """Format protocol responses for a human-readable terminal."""
    if result is None:
        return "(nil)"
    if isinstance(result, bytes):
        return repr(result)
    if isinstance(result, (list, tuple)):
        if not result:
            return "(empty list)"
        return "\n".join(f"{index}) {format_result(item)}" for index, item in enumerate(result, 1))
    return str(result)


def print_help(*args: str) -> None:
    if args:
        cmd = " ".join(args)
        helpline = query_help(cmd)
        if not helpline:
            print(f"Command {cmd!r} not found")
            return
        print(f"{cmd} — {helpline}")
        return
    print("Keevee REPL commands:")
    print("  help [command]  Show this help or basic command help")
    print("  clear           Clear the terminal screen")
    print("  history         Show command history")
    print("  exit, quit      Close the REPL")
    print("\nAny other input is sent directly to the Keevee server.")


def clear_screen() -> None:
    from os import system, name

    system("cls" if name == "nt" else "clear")

def dispatch_repl_command(command: str, args: list[str], history: list[str]):
    if command in ("exit", "quit"):
        return ReturnEnum.EXIT
    if command == "help":
        print_help(*args)
        return ReturnEnum.CONTINUE
    if command == "clear":
        clear_screen()
        return ReturnEnum.CONTINUE
    if command == "history":
        if not history:
            print("(no history)")
        else:
            for index, entry in enumerate(history, 1):
                print(f"{index:4}) {entry}")
        return ReturnEnum.CONTINUE
    return ReturnEnum.PASS


def main(host: str, port: int) -> None:
    db: Connection | None = None
    history: list[str] = []

    try:
        db = setup(host, port)
        print(f"Connected to Keevee at {host}:{port}. Type 'help' for assistance.")

        while True:
            try:
                inp = input(f"{host}:{port}> ").strip()
            except EOFError:
                print()
                break
            except KeyboardInterrupt:
                print("^C")
                continue

            if not inp:
                continue

            history.append(inp)

            try:
                args = split(inp)
            except ValueError as exc:
                print(f"ERR: malformed input: {exc}")
                continue

            if not args:
                continue

            command = args[0].lower()
            local_ret = ReturnEnum.PASS
            if command in REPL_COMMANDS:
                local_ret = dispatch_repl_command(command, args[1:], history)

            if local_ret == ReturnEnum.CONTINUE:
                continue
            if local_ret == ReturnEnum.EXIT:
                break

            try:
                result = db.execute(*args)
                print(format_result(result))
            except KeeveeError as exc:
                print(f"ERR: {exc}")
            except (BrokenPipeError, ConnectionError, OSError) as exc:
                print(f"ERR: connection failed: {exc}")
                break
            
            if command.lower() == "shutdown": # NOTE: I think adding this special command is enough
                break

    except (KeeveeError, ConnectionError, OSError) as exc:
        print(f"ERR: cannot connect to {host}:{port}: {exc}")
    except KeyboardInterrupt:
        print("\nInterrupted")
    finally:
        if db is not None:
            db.close()


def parse_args(argv: Iterable[str] | None = None) -> Any:
    parser = ArgumentParser("KeeveeREPL", description="REPL for Keevee")
    parser.add_argument("-H", "--host", default="127.0.0.1", help="Keevee server hostname")
    parser.add_argument("-p", "--port", default=6371, type=int, help="Keevee server port")
    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s {__version__}")
    return parser.parse_args(argv)


if __name__ == "__main__":
    arguments = parse_args()
    main(arguments.host, arguments.port)
