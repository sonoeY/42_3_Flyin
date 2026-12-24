#!/usr/bin/env python3

class ParseError(Exception):
    """Report an error encountered while parsing a map."""

    def __init__(self, message: str = "parse error\n") -> None:
        """
        Initialize the error with a message.

        Args:
            message: Description of the parsing error.
        """
        super().__init__(message)
