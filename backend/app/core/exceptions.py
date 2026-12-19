class NotFoundError(Exception):
    """Requested resource does not exist."""


class ConflictError(Exception):
    """Resource conflicts with an existing record or invariant."""
