from pathlib import Path
from subprocess import CalledProcessError, run

files = tuple(Path("keevee").rglob("*.pyd"))

for file in files:
    file.unlink()

try:
    run(["python", "setup.py", "clean", "--all"])
except CalledProcessError:
    pass
