from enum import IntEnum
from shlex import split

try:
    import readline  # noqa: F401 - enables command-line editing and history
except ImportError:
    pass

from keevee.client.connection import Connection
from keevee.error import KeeveeError
from keevee.repl.color import bright, color, style
from keevee.repl.helpdesk import print_query
from keevee.repl.renderer import clear_screen, format_result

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
        if tokens[0][0] == "#":
            continue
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
                inp = input(
                    f"\001{bright.CYAN_FG}\002{host}:{port}\001{style.RESET}\002> "
                ).strip()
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
            if command[0] == "#":
                continue
            if command == "reconnect":
                try:
                    db = reconnect_connection(db, host, port)
                    print(f"Reconnected to Keevee at {host}:{port}.")
                except (KeeveeError, ConnectionError, OSError) as exc:
                    db = None
                    print(
                        f"{color.RED_FG}ERR{style.RESET}: cannot reconnect to {host}:{port}: {exc}"
                    )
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
                print(f"{color.RED_FG}ERR{style.RESET}: {exc}")
            except (BrokenPipeError, ConnectionError, OSError) as exc:
                db = None
                print(f"{color.RED_FG}ERR{style.RESET}: connection failed: {exc}")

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
