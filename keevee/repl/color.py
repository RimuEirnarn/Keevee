from os import getenv
from typing import Callable, Literal

USE_COLOR = getenv("NO_COLOR") is None and getenv("TERM") != "dumb"

type ColorFn = Callable[[str], str]

class ColorStyle:
    BLACK_FG   = "\033[30m"
    BLACK_BG   = "\033[40m"
    RED_FG     = "\033[31m"
    RED_BG     = "\033[41m"
    GREEN_FG   = "\033[32m"
    GREEN_BG   = "\033[42m"
    YELLOW_FG  = "\033[33m"
    YELLOW_BG  = "\033[43m"
    BLUE_FG    = "\033[34m"
    BLYE_BG    = "\033[44m"
    MAG_FG     = "\033[35m"
    MAG_BG     = "\033[45m"
    CYAN_FG    = "\033[36m"
    CYAN_BG    = "\033[46m"
    WHITE_FG   = "\033[37m"
    WHITE_BG   = "\033[47m"
    DEFAULT_FG = "\033[39m"
    DEFAULT_BG = "\033[49m"

class BrightColorStyle:
    BLACK_FG   = "\033[90m"
    BLACK_BG   = "\033[100m"
    RED_FG     = "\033[91m"
    RED_BG     = "\033[101m"
    GREEN_FG   = "\033[92m"
    GREEN_BG   = "\033[102m"
    YELLOW_FG  = "\033[93m"
    YELLOW_BG  = "\033[103m"
    BLUE_FG    = "\033[94m"
    BLYE_BG    = "\033[104m"
    MAG_FG     = "\033[95m"
    MAG_BG     = "\033[105m"
    CYAN_FG    = "\033[96m"
    CYAN_BG    = "\033[106m"
    WHITE_FG   = "\033[97m"
    WHITE_BG   = "\033[107m"


class Style:
    USE_COLOR = USE_COLOR
    RESET         = "\033[0m"
    BOLD          = "\033[1m"
    DIM           = "\033[2m"
    ITALIC        = "\033[3m"
    UNDERLINE     = "\033[4m"
    BLINK         = "\033[5m"
    INVERSE       = "\033[7m"
    HIDDEN        = "\033[8m"
    STRIKETHROUGH = "\033[9m"
    color = ColorStyle()
    bright = BrightColorStyle()

    @staticmethod
    def make_256(cid: int, typeof: Literal["bg", "fg"] = "fg") -> ColorFn:
        d = "38;5;" if typeof == "fg" else "48;5;"
        return lambda s: f'\033[{d}{cid}m{s}\033[0m'
    
    @staticmethod
    def make_rgb(color: tuple[int, int, int], typeof: Literal["bg", "fg"] = "fg") -> ColorFn:
        d = "38;2;" if typeof == "fg" else "48;2;"
        r, g, b = color
        return lambda s: f'\033[{d}{r};{g};{b}m{s}\033[0m'

style = Style()
color = style.color
bright = style.bright
