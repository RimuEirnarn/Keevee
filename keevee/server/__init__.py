import logging
import os
import sys
from argparse import ArgumentParser
from pathlib import Path
from subprocess import Popen
from threading import Thread
from time import sleep, time
from typing import Any, Iterable

import keevee
from keevee.server.commands._registry import REGISTRY
from keevee.server.handler import KeeveeHandler
from keevee.server.server import KeeveeServer
from keevee.server.utils import LOGGER, get_clients, get_server, serverlock, set_server

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 6371


def configure_logging(level: int = logging.INFO) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s %(levelname)s [%(name)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )

    LOGGER.setLevel(level)
    LOGGER.addHandler(handler)
    LOGGER.propagate = False


def start_server(
    host: str = "127.0.0.1",
    port: int = 6371,
    log_level: int = logging.INFO,
    dev: bool = False,
):
    """Start keevee server with default host and port (127.0.0.1:6371)."""
    import keevee.server.commands

    global _server
    configure_logging(log_level)
    LOGGER.info(
        "server_start pid=%s host=%s port=%d dev=%s", os.getpid(), host, port, dev
    )
    LOGGER.info("registered_commands=%s total=%s", sorted(REGISTRY), len(REGISTRY))
    server = KeeveeServer((host, port), KeeveeHandler, dev=dev)
    set_server(server)
    with server:
        server.stats.started_at = time()
        if dev:
            source_watcher = Thread(
                target=watch_for_source_changes,
                name="keevee-source-watcher",
                daemon=True,
            )
            source_watcher.start()
            LOGGER.info("development_auto_reload_enabled")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            LOGGER.info("Have a great day~")
            server.shutdown()
            server.stats.started_at = -1
            set_server(None)


def parse_args(argv: Iterable[str] | None = None) -> Any:
    parser = ArgumentParser("Keevee Server", description="Keevee Server")
    parser.add_argument(
        "-H", "--host", default=DEFAULT_HOST, help="Keevee server hostname"
    )
    parser.add_argument(
        "-p", "--port", default=DEFAULT_PORT, type=int, help="Keevee server port"
    )
    parser.add_argument(
        "-d",
        "--dev",
        action="store_true",
        help="watch source files and restart when they change",
    )
    parser.add_argument(
        "-v", "--version", action="version", version=f"%(prog)s {keevee.__version__}"
    )
    parser.add_argument(
        "-l",
        "--log",
        type=int,
        choices=(
            logging.DEBUG,
            logging.INFO,
            logging.WARNING,
            logging.ERROR,
            logging.CRITICAL,
        ),
        default=logging.INFO,
    )
    return parser.parse_args(argv)


def start_server_cli():
    args = parse_args()
    start_server(args.host, args.port, dev=args.dev, log_level=args.log)


def source_fingerprint(root: Path | None = None) -> tuple[tuple[str, int, int], ...]:
    """Return a stable snapshot of Python source files below *root*."""
    if root is None:
        root = Path(keevee.__file__).resolve().parent

    result: list[tuple[str, int, int]] = []
    try:
        files = root.rglob("*.py")
        for path in files:
            try:
                stat = path.stat()
                result.append((str(path.resolve()), stat.st_mtime_ns, stat.st_size))
            except OSError:
                continue
    except OSError:
        return ()
    return tuple(sorted(result))


def restart_for_source_change() -> None:
    """Restart the current server process and preserve its original arguments."""
    LOGGER.info(
        "source_changed restarting server exe=%s, argv=%s",
        sys.executable,
        repr([sys.executable, *sys.argv]),
    )
    # os.execv(sys.executable, [sys.executable, *sys.argv])
    Popen([sys.executable, *sys.argv], executable=sys.executable, close_fds=True)
    os._exit(0)


def watch_for_source_changes(
    root: Path | None = None, poll_interval: float = 1.0
) -> None:
    """Watch Python source files and restart the process when they change."""
    snapshot = source_fingerprint(root)
    while True:
        sleep(poll_interval)
        current = source_fingerprint(root)
        if current != snapshot:
            restart_for_source_change()


__all__ = [
    "DEFAULT_HOST",
    "DEFAULT_PORT",
    "watch_for_source_changes",
    "restart_for_source_change",
    "source_fingerprint",
    "start_server_cli",
    "parse_args",
    "start_server",
    "configure_logging",
    "get_clients",
    "LOGGER",
    "get_server",
    "serverlock",
    "set_server",
    "KeeveeServer",
    "KeeveeHandler",
    "REGISTRY",
]
