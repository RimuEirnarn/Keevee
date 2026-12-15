class NoSuchCommandError(ValueError):
    """Command X does not exists"""


class UnwrapError(Exception):
    """Unwrapping for a different result"""


class ProtocolError(ValueError):
    """Invalid protocol request"""


class KeeveeError(Exception):
    """Keevee Error"""
