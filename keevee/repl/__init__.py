from argparse import ArgumentParser
from enum import IntEnum
from shlex import split
from typing import Any, Iterable

try:
    import readline  # noqa: F401 - enables command-line editing and history
except ImportError:
    pass

import keevee
from keevee.client.connection import Connection
from keevee.error import KeeveeError
from keevee.repl.helpdesk import print_query
from keevee.repl.color import color, style, bright

__version__ = "0.0.1"

REPL_COMMANDS = ("exit", "quit", "help", "clear", "history", "reconnect")


class ReturnEnum(IntEnum):
    EXIT = -1
    CONTINUE = 0
    PASS = 1


class EarlyExit(BaseException):
    """Early exit"""


def read_execute(db: Connection, path: str):
    with open(path, encoding="utf-8") as f:
        data = tuple(a.strip() for a in f.readlines())
    for line in data:
        tokens = split(line)
        if tokens[0].lower() == "exit":
            return ReturnEnum.EXIT
        print(f"[IMPORT] >>> {line}")
        print("[IMPORT] <<<", db.execute(*tokens))
    return ReturnEnum.PASS


def setup(host: str, port: int) -> Connection:
    """Connect to a Keevee server and show its connection banner."""
    db = Connection(host, port)
    print(db.execute("SERVERINFO"))
    return db


def reconnect(host: str, port: int, db: Connection | None = None) -> Connection:
    """Reconnect to a Keevee server, optionally closing an existing connection."""
    if db is not None:
        try:
            db.close()
        except ConnectionError, OSError:
            pass
    return setup(host, port)


def reconnect_connection(db: Connection | None, host: str, port: int) -> Connection:
    """Close a dead or existing connection and try to connect again."""
    return reconnect(host, port, db)


def format_result(result: Any) -> str:
    """Format protocol responses for a human-readable terminal."""
    if result is None:
        return f"{style.DIM}(nil){style.RESET}"
    if isinstance(result, bytes):
        return f"{bright.GREEN_FG}{repr(result)}{style.RESET}"
    if isinstance(result, (list, tuple)):
        if not result:
            return f"{style.DIM}(empty list){style.RESET}"
        return "\n".join(
            f"{index}) {format_result(item)}" for index, item in enumerate(result, 1)
        )
    if isinstance(result, dict):
        if not result:
            return "(empty map)"
        return "\n".join(
            f"{bright.GREEN_FG}{key}{style.RESET} -> {format_result(value)}" for key, value in result.items()
        )
    if isinstance(result, (int, float)):
        return f"{color.YELLOW_FG}{result}{style.RESET}"

    return f"{bright.GREEN_FG}{result}{style.RESET}"


def print_help(*args: str) -> None:
    if args:
        cmd = " ".join(args)
        print_query(cmd)
        return
    print("Keevee REPL commands:")
    print("  help [command]  Show this help or basic command help")
    print("  clear           Clear the terminal screen")
    print("  history         Show command history")
    print("  reconnect       Reconnect to the Keevee server")
    print("  exit, quit      Close the REPL")
    print("\nAny other input is sent directly to the Keevee server.")


def clear_screen() -> None:
    from os import name, system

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
    if command == "reconnect":
        return ReturnEnum.CONTINUE
    if command == "history":
        if not history:
            print("(no history)")
        else:
            for index, entry in enumerate(history, 1):
                print(f"{index:4}) {entry}")
        return ReturnEnum.CONTINUE
    return ReturnEnum.PASS


def repl(host: str, port: int, init_file: str | None = None) -> None:
    db: Connection | None = None
    history: list[str] = []

    try:
        db = setup(host, port)
        print(f"Connected to Keevee at {host}:{port}. Type 'help' for assistance.")
        if init_file:
            print("Init file detected, reading...")
            if read_execute(db, init_file) == ReturnEnum.EXIT:
                raise EarlyExit

        while True:
            try:
                inp = input(f"{bright.CYAN_FG}{host}:{port}{style.RESET}> ").strip()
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
            if command == "reconnect":
                try:
                    db = reconnect_connection(db, host, port)
                    print(f"Reconnected to Keevee at {host}:{port}.")
                except (KeeveeError, ConnectionError, OSError) as exc:
                    db = None
                    print(f"ERR: cannot reconnect to {host}:{port}: {exc}")
                continue

            local_ret = ReturnEnum.PASS
            if command in REPL_COMMANDS:
                local_ret = dispatch_repl_command(command, args[1:], history)

            if local_ret == ReturnEnum.CONTINUE:
                continue
            if local_ret == ReturnEnum.EXIT:
                break

            try:
                if db is None:
                    raise ConnectionError("not connected; use RECONNECT")
                result = db.execute(*args)
                print(format_result(result))
            except KeeveeError as exc:
                print(f"ERR: {exc}")
            except (BrokenPipeError, ConnectionError, OSError) as exc:
                db = None
                print(f"ERR: connection failed: {exc}")

            if (
                command.lower() == "shutdown"
            ):  # NOTE: I think adding this special command is enough
                break

    except (KeeveeError, ConnectionError, OSError) as exc:
        print(f"ERR: cannot connect to {host}:{port}: {exc}")
    except KeyboardInterrupt:
        print("\nInterrupted")
    except EarlyExit:
        pass
    finally:
        if db is not None:
            db.close()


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
