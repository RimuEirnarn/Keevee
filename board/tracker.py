"""Track todolist"""

import argparse
import os
import re
import sys
import time
from typing import Literal

HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
CHECK = re.compile(r"^(\s*)[-*+]\s+\[([ xX])\]\s+(.*?)\s*$")


class Node:
    label: str
    kind: Literal["root", "heading", "task"]
    level: int
    done: bool
    children: list[Node]

    def __init__(
        self,
        label: str,
        kind: Literal["root", "heading", "task"],
        level: int = 0,
        done: bool = False,
    ):
        self.label = label
        self.kind = kind
        self.level = level
        self.done = done
        self.children = []

    def counts(self):
        """(done, total) counted over leaf tasks only, so nothing is double counted."""
        if self.kind == "task" and not self.children:
            return (1 if self.done else 0), 1
        done = tasks = 0
        for counter in self.children:
            child_done, child_tasks = counter.counts()
            done += child_done
            tasks += child_tasks
        return done, tasks


def parse(text):
    root = Node("TODO", "root")
    stack = [root]
    for raw in text.splitlines():
        line = raw.expandtabs(4)
        matched = HEADING.match(line)
        if matched:
            level = len(matched.group(1))
            while len(stack) > 1 and not (
                stack[-1].kind == "heading" and stack[-1].level < level
            ):
                stack.pop()
            while stack[-1].kind == "task":
                stack.pop()
            node = Node(matched.group(2), "heading", level)
            stack[-1].children.append(node)
            stack.append(node)
            continue
        matched = CHECK.match(line)
        if matched:
            indent = len(matched.group(1))
            while stack[-1].kind == "task" and stack[-1].level >= indent:
                stack.pop()
            node = Node(
                matched.group(3), "task", indent, matched.group(2).lower() == "x"
            )
            stack[-1].children.append(node)
            stack.append(node)
    return root


class Style:
    def __init__(self, color: bool):
        self.color = color

    def wrap(self, code: str, string: str):
        return f"\033[{code}m{string}\033[0m" if self.color else string

    def green(self, string):
        return self.wrap("32", string)

    def yellow(self, string):
        return self.wrap("33", string)

    def red(self, string):
        return self.wrap("31", string)

    def dim(self, string):
        return self.wrap("2", string)

    def bold(self, string):
        return self.wrap("1", string)


def bar(done: int, total: int, style: Style, width: int = 20):
    if total == 0:
        return style.dim("-" * width) + "   n/a"
    ratio = done / total
    filled = round(ratio * width)
    paint = style.green if ratio == 1 else style.yellow if ratio >= 0.5 else style.red
    return paint("█" * filled) + style.dim("░" * (width - filled)) + f" {ratio:4.0%}"


def render(
    node: Node,
    style: Style,
    depth: int,
    pending: int,
    prefix: str = "",
    level: int = 0,
    out: list[str] | None = None,
):
    out = out if out is not None else []
    for c in node.children:
        d, t = c.counts()
        if c.kind == "task" and not c.children:
            if pending and c.done:
                continue
            mark = style.green("[x]") if c.done else "[ ]"
            label = style.dim(c.label) if c.done else c.label
            out.append(f"{prefix}{mark} {label}")
            continue
        if t == 0:  # empty heading/container, nothing to track
            continue
        if pending and d == t:
            continue
        name = style.bold(c.label) if c.kind == "heading" else c.label
        out.append(f"{prefix}{name}  {bar(d, t, style, 14)}  {style.dim(f'{d}/{t}')}")
        if depth is None or level + 1 < depth:
            render(c, style, depth, pending, prefix + "  ", level + 1, out)
    return out


def report(path: str, style: Style, depth: int, pending: int):
    with open(path, encoding="utf-8") as f:
        root = parse(f.read())
    done, tasks = root.counts()
    lines = [style.bold(f"== {os.path.basename(path)} =="), ""]
    lines += render(root, style, depth, pending)
    lines += [
        "",
        style.bold("Overall ")
        + bar(done, tasks, style, 30)
        + f"  ({done}/{tasks} tasks, {tasks - done} left)",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "file", nargs="?", default="todo.md", help="File to the todolist"
    )
    parser.add_argument("--depth", type=int, default=None, help="The depth of subtasks")
    parser.add_argument(
        "--pending", action="store_true", help="Hide fully completed branches"
    )
    parser.add_argument(
        "--watch", action="store_true", help="Re-render whenever the file changes"
    )
    parser.add_argument("--no-color", action="store_true", help="Return with no color")
    args = parser.parse_args()

    style = Style(
        sys.stdout.isatty() and not args.no_color and os.environ.get("NO_COLOR") is None
    )

    if not args.watch:
        print(report(args.file, style, args.depth, args.pending))
        return

    last = None
    try:
        while True:
            mtime = os.path.getmtime(args.file)
            if mtime != last:
                last = mtime
                if style.color:
                    print("\033[2J\033[H", end="")
                print(report(args.file, style, args.depth, args.pending))
                print(style.dim("\nwatching for changes... (Ctrl+C to quit)"))
            time.sleep(0.5)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
