from pathlib import Path

from mypyc.build import mypycify
from setuptools import find_packages, setup

ROOT = Path("keevee")

SOURCES = [
    *ROOT.joinpath("engine").rglob("*.py"),
    *ROOT.joinpath("server").rglob("*.py"),
]

SOURCES = [str(path) for path in SOURCES if path.stem != "_windows_memory"]

setup(
    name="keevee",
    packages=find_packages(include=["keevee", "keevee.*"]),
    ext_modules=mypycify([*SOURCES, "--check-untyped-defs"]),
)
