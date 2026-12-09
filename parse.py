# import sys
from pathlib import Path


class Parse:
    def __init__(self, file: Path):
        self.file = file

    def read_line(self):
        i: int = 0

        with open(self.file, mode="r", encoding="utf-8") as f:
            while (f.readline() != "")
                # read each line
