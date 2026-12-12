import sys
from pathlib import Path

# 後々parse 内で行う。
from parse import parse_map


def main(argv: list[str]) -> int:

    print(len(argv))

    if (len(argv) != 2):
        print("Useage: uv run flyin.c <file>")
        return 1
    try:
        # parse and set map data
        file_path = Path(argv[1])
        # mapdata = parse_map(file_path) にしたい
        parse_map(file_path)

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
