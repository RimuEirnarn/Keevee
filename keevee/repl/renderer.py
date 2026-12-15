from typing import Any
from keevee.repl.color import style, color, bright
from shlex import split

def clear_screen() -> None:
    from os import name, system

    system("cls" if name == "nt" else "clear")


def format_result(result: Any) -> str:
    """Format protocol responses for a human-readable terminal."""
    if result is None:
        return f"{style.DIM}(nil){style.RESET}"
    if isinstance(result, bytes):
        return f"{bright.GREEN_FG}{result!r}{style.RESET}"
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


