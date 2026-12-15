from typing import Type

try:
    from mypy_extensions import trait
except ImportError:

    def trait[_T](cls: _T) -> _T:
        return cls
