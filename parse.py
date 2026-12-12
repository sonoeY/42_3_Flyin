import sys
from pathlib import Path
from pydantic import BaseModel, Field, field_validator, model_validator


MAP_PREFIX = ["nb_drones", "start_hub", "end_hub", "hub", "connection"]


class ParseError(Exception):
    def __init__(self, message: str = "parse error\n") -> None:
        super().__init__(message)


class MapData(BaseModel):
    nb_drones: int = Field(ge=0)
    hubs: list[dict]
    connections: list[dict]


# expected to reaturn MAP_DATASET
def parse_map(path: Path) -> MapData:
    _load_map(path)


# tmp return None
# def _load_map(file_path: Path) -> dict[str, str]:
def _load_map(path: Path) -> None:
    raw: dict[str, str] = {
        "nb_drones": None,
        "hubs": [],
        "connections": [],
    }

    try:
        with path.open(mode="r", encoding="utf-8") as f:
            first_content_line: bool = True
            i: int = 0

            for line in f:
                i += 1

                # skip (newline) or (line start with "#")
                line = line.strip()
                if line.startswith("#"):
                    continue
                # if not line and first_content_line:
                #     first_content_line = False
                #     continue

                # check if line has ":"
                if ":" not in line:
                    raise ParseError(f"line {i}: missing ':'")

                prefix, value = line.split(":", 1)
                prefix = prefix.strip()
                value = value.strip()

                # check if line has proper pair of brackets -> あとの処理にまわしてもよいかも
                # if ("[" in value and not value.endswith("]")) or ("[" not in value and "]" in value):
                #     raise ParseError(f"line {i}: invalid brackets")

                if first_content_line:
                    if prefix != "nb_drones":
                        raise ParseError(f"line {i}: the first non-comment line should be 'nb_drones'")
                    first_content_line = False
                    raw["nb_drones"] = value

                # if prefix == ""

                # need to consider
                if (prefix in MAP_PREFIX):
                    print(f"line[{i}]: {line}")

    except OSError as e:
        raise ParseError(f"could not load {path}: {e}", file=sys.stderr) from e
    # return raw
