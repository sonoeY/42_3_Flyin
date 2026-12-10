import sys
# from pathlib import Path
from parse import Parse


def main(argv: list[str]) -> int:

    print(len(argv))

    if (len(argv) != 2):
        print("Useage: uv run flyin.c <file>")
        return 1
    try:
        # parse and set map data
        file = Parse(argv[1])
        file.gen_mapdata()
        # dataset :MAPDATA = file.gen_mapdata()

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
