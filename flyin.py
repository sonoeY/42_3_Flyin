import sys
# from pathlib import Path
from parse import Path


def main(argv: list[str]) -> None:

    if (sys.argc(argv) != 4):
        print("Useage: uv run flyin.c <file>")
        return 1
    file_path = Path(argv[3])
    
    # print("Hello from git-flyin!")


if __name__ == "__main__":
    sys.exit(main(sys.argv))
