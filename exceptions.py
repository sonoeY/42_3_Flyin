class ParseError(Exception):
    """
    Parse Error
    """
    def __init__(self, message: str = "parse error\n") -> None:
        super().__init__(message)
