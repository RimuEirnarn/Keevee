from pathlib import Path

from mypyc.build import mypycify
from setuptools import find_packages, setup

sources = [
    str(path) for path in Path("keevee").rglob("*.py") if path.stem != "_windows_memory"
]

setup(
    name="keevee",
    packages=find_packages(include=["keevee", "keevee.*"]),
    ext_modules=mypycify([*sources, "--check-untyped-defs"], opt_level="1"),
)
