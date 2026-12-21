from pathlib import Path
from exceptions import ParseError
from enum import Enum
from pydantic import BaseModel, Field
# from typing import TypeAlias
# from pydantic import BaseModel, Field, field_validator, model_validator


# -------------------------pydantic models-----------------------
class ZoneType(Enum):
    """Define the supported zone types."""
    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


class Zone(BaseModel):
    """Represent a zone name, coordinate, type, color, and its capacity."""
    zone_name: str
    coordinate: tuple[int, int]
    zone_type: ZoneType = Field(default=ZoneType.NORMAL)
    color: str | None = None
    max_drones: int = Field(default=1, ge=1)

    # @model_validator(mode="before")
    # 開始・終了ゾーンのdrone数 = int最大値


class Connection(BaseModel):
    """Represent a connection between two zones and its capacity."""
    zone1: Zone
    zone2: Zone
    max_link_capacity: int = Field(default=1, ge=1)


class MapData(BaseModel):
    """Store the parsed drone count, zones, and connections."""
    nb_drones: int = Field(ge=1)
    start: Zone
    end: Zone
    hubs: list[Zone] = Field(default_factory=list)
    connections: list[Connection] = Field(default_factory=list)

    # @model_validator(mode="after")
    # connection: a-b / b-a を含む接続の重複チェック

    # @model_validator(mode="after")
    # ゾーン名の重複してる？


# ----------------------------parser----------------------------------
class MapParser:
    """Parse a map file into zones, connections, and map data."""

    def __init__(self, path: Path) -> None:
        """
        Initialize a parser for a map file.

        Args:
            path: Path to the map file.
        """
        self.path = path
        self.line_num: int = 0
        self.first_noncomment_line: bool = True

        self.nb_drones: str = ""
        self.start: Zone | None = None
        self.end: Zone | None = None
        self.hubs: list[Zone] = []
        self.connections: list[Connection] = []

        self.zones_dict: dict[str, Zone] = {}

    # def parse(self) -> None:
    def parse(self) -> MapData:
        """
        Read the map file and build map data.

        Returns:
            The parsed map data.

        Raises:
            ParseError: If the file cannot be read or parsed.
        """
        try:
            # with open で一行ずつ読み取る
            with self.path.open(mode="r", encoding="utf-8") as f:

                for line in f:
                    self.line_num += 1

                    # skip (newline) or (line start with "#")
                    line = line.strip()
                    if line.startswith("#"):
                        continue

                    if self.first_noncomment_line:
                        if not line.startswith("nb_drones"):
                            raise ParseError(f"line {self.line_num}: the first non-comment line should be 'nb_drones'")
                        self.first_noncomment_line = False

                    if not line:
                        continue

                    # check if line has　separator":"
                    if ":" not in line:
                        raise ParseError(f"line {self.line_num}: separator ':' is missing")
                    prefix, value, metadata = self._split_line(line)

                    if prefix == "nb_drones":
                        self.nb_drones = value
                        continue

                    elif prefix in ["start_hub", "end_hub", "hub"]:
                        if prefix == "start_hub" and not self.start:
                            self.start = self._set_zone_data(value, metadata)
                            if self.start.zone_name in self.zones_dict:
                                raise ParseError(f"line {self.line_num}: '{self.start.zone_name}' is already exist")
                            self.zones_dict[self.start.zone_name] = self.start
                        elif prefix == "end_hub" and not self.end:
                            self.end = self._set_zone_data(value, metadata)
                            if self.end.zone_name in self.zones_dict:
                                raise ParseError(f"line {self.line_num}: '{self.end.zone_name}' is already exist")
                            self.zones_dict[self.end.zone_name] = self.end
                        elif prefix == "hub":
                            new_hub = self._set_zone_data(value, metadata)
                            self.hubs.append(new_hub)
                            if new_hub.zone_name in self.zones_dict:
                                raise ParseError(f"line {self.line_num}: '{new_hub.zone_name}' is already exist")
                            self.zones_dict[new_hub.zone_name] = new_hub
                        else:
                            raise ParseError(f"line {self.line_num}: '{prefix}' is duplicated")
                        continue

                    elif prefix == "connection":
                        new_connection = self._set_connection_data(value, metadata)
                        self.connections.append(new_connection)
                        continue

                    else:
                        raise ParseError(f"line {self.line_num}: prefix '{prefix}' is unknown")

            # 必須のキーがあるかないか
            if not self.start:
                raise ParseError(f"line {self.line_num}: 'start_hub' is not defined")
            if not self.end:
                raise ParseError(f"line {self.line_num}: 'end_hub' is not defined")
            if not self.connections:
                raise ParseError(f"line {self.line_num}: 'connections' are not defined")

            return MapData.model_validate({
                "nb_drones": self.nb_drones,
                "start": self.start,
                "end": self.end,
                "hubs": self.hubs,
                "connections": self.connections
            })

        except FileNotFoundError as e:
            raise ParseError(f"line {self.line_num}: could not found {self.path}: {e}") from e
        except OSError as e:
            raise ParseError(f"line {self.line_num}: could not load {self.path}: {e}") from e
        except ParseError:
            raise
        except Exception as e:
            raise ParseError(f"line {self.line_num}: could not parse {self.path}: {e}") from e

    def _set_zone_data(self, value: str, metadata: str) -> Zone:
        """
        Build a zone from its definition and metadata.

        Args:
            value: Zone name and coordinates.
            metadata: Bracketed zone metadata, or an empty string.

        Returns:
            The parsed zone.

        Raises:
            ParseError: If the zone definition or metadata has invalid syntax.
        """
        meta_dict: dict[str, str] = {}

        if value:
            zone_data = value.split()
        if not value or not (len(zone_data) == 3) or "" in zone_data:
            raise ParseError(f"line {self.line_num}: hub data sould be '<prefix>: <zone_name> <x> <y>'")
        elif '-' in zone_data[0]:
            raise ParseError(f"line {self.line_num}: cannot use '-' for zone_name")
        zone_name, x, y = zone_data[:3]

        if metadata:
            meta_dict = self._split_metadata(meta_dict, metadata, "zone")

        return Zone.model_validate({
            "zone_name": zone_name,
            "coordinate": (x, y),
            "zone_type": ZoneType(meta_dict.get("zone", "normal")),
            "color": meta_dict.get("color", None),
            "max_drones": meta_dict.get("max_drones", 1),
        })

    def _set_connection_data(self, value: str, metadata: str) -> Connection:
        """
        Build a connection from its definition and metadata.

        Args:
            value: Names of the two connected zones, separated by a hyphen.
            metadata: Bracketed connection metadata, or an empty string.

        Returns:
            The parsed connection.

        Raises:
            ParseError: If the connection definition or metadata has invalid syntax.
        """
        meta_dict: dict[str, str] = {}

        if not value:
            raise ParseError(f"line {self.line_num}: connection data is empty")
        if '-' not in value:
            raise ParseError(f"line {self.line_num}: '-' is missing")
        if not value.count("-") == 1:
            raise ParseError(f"line {self.line_num}: '-' found more than one time")
        zone1_name, zone2_name = value.split("-")
        if not zone1_name.strip() or not zone2_name.strip():
            raise ParseError(f"line {self.line_num}: zone is empty")
        if zone1_name[-1].isspace() or zone2_name[0].isspace():
            raise ParseError(f"line {self.line_num}: found extra spaces around '-'")
        if zone1_name not in self.zones_dict or zone2_name not in self.zones_dict:
            raise ParseError(f"line {self.line_num}:found undefined zone name")

        if metadata:
            meta_dict = self._split_metadata(meta_dict, metadata, "connection")

        return Connection.model_validate({
                "zone1": self.zones_dict[zone1_name],
                "zone2": self.zones_dict[zone2_name],
                "max_link_capacity": meta_dict.get("max_link_capacity", 1)
            })

    def _split_line(self, line: str) -> tuple[str, str, str]:
        """
        Split a map line into its prefix, value, and metadata.

        Args:
            line: A map line containing a colon.

        Returns:
            A tuple containing the prefix, value, and bracketed metadata.
            The metadata is an empty string when omitted.

        Raises:
            ParseError: If the line or metadata has invalid syntax.
        """
        prefix, contents = line.split(":", 1)
        if not (prefix or contents):
            raise ParseError(f"line {self.line_num}: must need prefix and content")
        prefix = prefix.strip()
        contents = contents.strip()
        value, metadata = self._split_contents(contents)
        return (prefix, value, metadata)

    def _split_contents(self, contents: str) -> tuple[str, str]:
        """
        Separate the value from optional bracketed metadata.

        Args:
            contents: Text following the prefix and colon.

        Returns:
            A tuple containing the value and bracketed metadata.
            The metadata is an empty string when omitted.

        Raises:
            ParseError: If the metadata brackets are invalid.
        """

        # check bracket format is proper
        if "[" not in contents and "]" not in contents:
            value = contents
            metadata = ""
            return (value, metadata)
        elif "[" not in contents or "]" not in contents:
            raise ParseError(f"line {self.line_num}: missing pair brackets")
        elif not contents.count("[") == 1 or not contents.count("]") == 1:
            raise ParseError(f"line {self.line_num}: found duplicated brackets")

        bracket = contents.find("[")
        value = contents[:bracket].strip()
        metadata = contents[bracket:].strip()

        if not metadata.startswith("[") or not metadata.endswith("]"):
            raise ParseError(f"line {self.line_num}: metadata should enclose with '[' and ']'")
        return (value, metadata)

    def _split_metadata(self, meta_dict: dict[str, str], src: str, data_type: str) -> dict[str, str]:
        """
        Parse metadata entries into a dictionary.

        Args:
            meta_dict: Dictionary to update with parsed entries.
            src: Bracketed metadata text.
            data_type: Either "zone" or "connection".

        Returns:
            The updated metadata dictionary.

        Raises:
            ParseError: If an entry is malformed, unknown, or duplicated.
        """
        meta_text = src[1:-1].strip()
        meta_parts = meta_text.split()
        for parts in meta_parts:
            if "=" not in parts or not parts.count("=") == 1:
                raise ParseError(f"line {self.line_num}: metadata format should be <KEY=VALUE>")
            keys, vals = parts.split("=")
            if not keys or not vals:
                raise ParseError(f"line {self.line_num}: metadata should have both KEY and VALUE")

            if data_type == "zone" and keys not in ["zone", "color", "max_drones"]:
                raise ParseError(f"line {self.line_num}: unknown metadata key: {keys}")
            elif data_type == "connection" and not keys == "max_link_capacity":
                raise ParseError(f"line {self.line_num}: unknown metadata key: {keys}")

            if keys in meta_dict:
                raise ParseError(f"line {self.line_num}: duplicate metadata key: {keys}")
            meta_dict[keys] = vals
        return meta_dict
