import sys
from pathlib import Path
from exceptions import ParseError
from enum import Enum
from typing import Any
from pydantic import BaseModel, Field, field_validator, model_validator


class ZoneType(Enum):
    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


class Zone(BaseModel):
    zone_name: str
    coordinate: tuple[int, int]
    zone_type: ZoneType = Field(default=ZoneType.NORMAL)
    color: str | None = None
    max_drones: int = Field(default=1, ge=1)

    # @model_validator(mode="before")
    # ハイフン・空白を含んでる？

    # @model_validator(mode="before")
    # 開始・終了ゾーンのdrone数 = int最大値


class Connection(BaseModel):
    zone1: Zone
    zone2: Zone
    max_link_capacity: int = Field(default=1, ge=1)

    # @model_validator(mode="after")
    # ゾーン名の重複してる？


class MapData(BaseModel):
    nb_drones: int = Field(ge=1)
    start: Zone
    end: Zone
    hubs: list[Zone] = Field(default_factory=list)
    connections: list[Connection] = Field(default_factory=list)

    # @model_validator(mode="after")
    # start, end の座標が重なってないか

    # @model_validator(mode="after")
    # connection: a-b / b-a を含む接続の重複チェック


# !!..........main function.............!! reaturn MAP_DATASET
def parse_map(path: Path) -> MapData:
    raw: dict[str, Any] = _load_map(path)
    # print(f"{raw}")
    return MapData.model_validate(raw)


# tmp return None
def _load_map(path: Path) -> dict[str, str]:

    raw: dict[str, Any] = {
        "nb_drones": str,
        "start": dict[str, str],
        "end": dict[str, str],
        "hubs": list[dict[str, str]],
        "connections": list[dict[str, str]],
    }

    exit_zone: list[str] = []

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

                if first_content_line:
                    if not line.startswith("nb_drones"):
                        raise ParseError(f"line {i}: the first non-comment line should be 'nb_drones'")
                    first_content_line = False

                elif not line:
                    continue

                # check if line has　separator":"
                if ":" not in line:
                    raise ParseError(f"line {i}: missing ':'")

                prefix, value = line.split(":", 1)
                prefix = prefix.strip()
                value = value.strip()

                if prefix == "nb_drones":
                    raw["nb_drones"] = value

                elif prefix in ["start_hub", "end_hub", "hub"]:
                    zone: dict[str, str] = {
                        "zone_name": str,
                        "coordinate": tuple[str, str],
                        "zone_type": str,
                        "color": str,
                        "max_drones": str,
                    }

                    parts: list[str] = value.split(maxsplit=3)
                    if len(parts) < 3:
                        raise ParseError(f"line {i}: hub needs <name> <x> <y>, at least")
                    zone_name, x, y = parts[:3]
                    metadata = ""
                    if parts[3]:
                        metadata = parts[3]
                    zone["zone_name"] = zone_name
                    zone["coordinate"] = (x, y)

                    # METADATA分割だるいかも、、、、、、、、、、、[] の対の検証。key = valueの検証
                    # parts = metadata
                    # zone["zone_type"]


                elif prefix == "connection":
                    ...

                else:
                    raise ParseError(f"line {i}: prefix '{prefix}' is unknown")

                # check if line has proper pair of brackets -> あとの処理にまわしてもよいかも
                # if ("[" in value and not value.endswith("]")) or ("[" not in value and "]" in value):
                #     raise ParseError(f"line {i}: invalid brackets")

                # need to consider
                # if (prefix in MAP_PREFIX):
                #     print(f"line[{i}]: {line}")

                return raw

    except OSError as e:
        raise ParseError(f"could not load {path}: {e}", file=sys.stderr) from e
