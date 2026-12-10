# import sys
# from pathlib import Path


class Parse:
    def __init__(self, file: str):
        self.file = file

    # expected to reaturn MAP_DATASET
    def gen_mapdata(self):

        with open(self.file, mode="r", encoding="utf-8") as f:
            i: int = 0

            for line in f:
                i += 1

                # skip: line start with "#" OR newline
                if (line.strip().startswith("#") or line.strip() == ""):
                    continue
                print(f"line[{i}]: {line}", end="")
