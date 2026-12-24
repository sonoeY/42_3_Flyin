#!/usr/bin/env python3

import sys
from pathlib import Path
from parser import MapParser


def main(argv: list[str]) -> int:
    """
    Parse the map file specified on the command line.

    Args:
        argv: Command-line arguments, including the program name.

    Returns:
        0 on success, or 1 if arguments or parsing fail.
    """

    if (len(argv) != 2):
        print("Useage: uv run flyin.c <file>")
        return 1
    try:
        # parse and set map data
        file_path = Path(argv[1])
        map_parser = MapParser(file_path)
        map_data = map_parser.parse()

        # print(f"{map_data}")
        # print("OK")

        return 0
    except OSError as e:
        print(f"{e}", file=sys.stderr)
    # parse exception
    # argo exception
    except Exception as e:
        print(f"{e}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
