import os
import sys
from argparse import ArgumentParser
from collections.abc import Iterable
from pathlib import Path
from subprocess import Popen
from threading import Thread
from time import sleep, time
from typing import Any, Literal

import keevee
from keevee.server.commands._registry import REGISTRY
from keevee.server.config import DEFAULT_HOST, DEFAULT_PORT, load_config
from keevee.server.handler import KeeveeHandler
from keevee.server.logs import LOGGER, configure_logging
from keevee.server.server import KeeveeServer
from keevee.server.types import LogLevel
from keevee.server.utils import get_clients, get_server, serverlock, set_server


def start_server(
    host: str = "127.0.0.1",
    port: int = 6371,
    log_level: LogLevel | Literal["unset"] = "unset",
    config_file: str = "",
    dev: bool = False,
):
    """Start keevee server with default host and port (127.0.0.1:6371)."""
    import keevee.server.commands

    global _server
    config = load_config(config_file or "")
    if not config_file:
        config.host = host
        config.port = port
    config.logging.level = log_level if log_level != "unset" else config.logging.level

    configure_logging(config.logging)
    LOGGER.info(
        "server_start pid=%s host=%s port=%d dev=%s", os.getpid(), host, port, dev
    )
    LOGGER.info(
        "commands_init registered_commands=%s total=%s", sorted(REGISTRY), len(REGISTRY)
    )
    if config_file:
        LOGGER.info(f"use_config path=%s", repr(Path(config_file).as_posix()))
    server = KeeveeServer((config.host, config.port), KeeveeHandler, dev=dev)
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
            LOGGER.info("development auto_reload_enabled=true")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            LOGGER.info("server_shutdown Have a great day~")
            server.shutdown()
            server.stats.started_at = -1
            set_server(None)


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
        type=str,
        choices=("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL", "unset"),
        default="unset",
    )
    parser.add_argument("-c", "--config", help="Keevee server toml configuration file")
    return parser.parse_args(argv)


def start_server_cli():
    args = parse_args()
    start_server(
        args.host or DEFAULT_HOST,
        args.port or DEFAULT_PORT,
        dev=args.dev or False,
        log_level=args.log or "unset",
        config_file=args.config or "",
    )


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
