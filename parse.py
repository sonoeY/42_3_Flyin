# import sys
# from pathlib import Path

MAP_PREFIX = ["nb_drones", "start_hub", "end_hub", "hub", "connection"]


class Parse:
    def __init__(self, file_path: str):
        self.file_path = file_path

    # expected to reaturn MAP_DATASET
    def gen_mapdata(self):
        #　使いたい変数やフラグなどを定義する
        #
        #

        with open(self.file_path, mode="r", encoding="utf-8") as f:
            i: int = 0

            for line in f:
                i += 1

                # 以降parse 続く
                # skip: line start with "#" OR newline
                if (line.strip().startswith("#") or line.strip() == ""):
                    continue

                # if required_prefix
                prefix, value = line.split(":")
                if (prefix in MAP_PREFIX):
                    print(f"line[{i}]: {line}", end="")
