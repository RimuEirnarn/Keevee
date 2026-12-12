class NoSuchCommandError(ValueError):
    """Command X does not exists"""


class UnwrapError(RuntimeError):
    """Unwrapping for a different result"""


class ProtocolError(ValueError):
    """Invalid protocol request"""


class KeeveeError(Exception):
    """Keevee Error"""
