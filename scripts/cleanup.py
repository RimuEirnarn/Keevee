from pathlib import Path
from subprocess import CalledProcessError, run

files = tuple(Path("keevee").rglob("*.pyd"))
files = (*files, *tuple(Path(".").glob("*.pyd")))

for file in files:
    try:
        file.unlink()
    except FileNotFoundError, PermissionError:
        pass

try:
    run(["python", "setup.py", "clean", "--all"])
except CalledProcessError:
    pass
