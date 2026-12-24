#!/usr/bin/env python3

from pathlib import Path
from typing import TypeAlias
from exceptions import ParseError
from .pydantic_model import MapData, ZoneType, Zone, Connection

ZonePair: TypeAlias = tuple[Zone, Zone]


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
        self.connections_list: list[ZonePair] = []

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

                    if line.startswith("#"):
                        continue
                    elif "#" in line:
                        line = line.split("#")[0]
                    # space再検討する
                    line = line.strip()

                    if self.first_noncomment_line:
                        if not line.startswith("nb_drones"):
                            raise ParseError(f"line {self.line_num}: the first non-comment line should be 'nb_drones'")
                        self.first_noncomment_line = False

                    if not line:
                        continue

                    if ":" not in line:
                        raise ParseError(f"line {self.line_num}: ':' is missing after prefix")
                    elif line.count(":") > 1:
                        raise ParseError(f"line {self.line_num}: ':' used more than once")
                    prefix, value, metadata = self._split_line(line)
                    if not prefix or not value:
                        raise ParseError(f"line {self.line_num}: line shoud have '<prefix>: <data>'")

                    if prefix == "nb_drones":
                        self.nb_drones = self._set_nb_drones(prefix, value)
                        continue

                    elif prefix in ["start_hub", "end_hub", "hub"]:
                        self._set_zone_data(prefix, value, metadata)
                        continue

                    elif prefix == "connection":
                        new_connection = self._set_connection_data(value, metadata)
                        self.connections.append(new_connection)
                        continue

                    else:
                        raise ParseError(f"line {self.line_num}: prefix '{prefix}' is unknown")

            # 必須のキーがあるかないか
            if not self.start:
                raise ParseError(f"line {self.line_num}: 'start_hub' is uninitialized")
            if not self.end:
                raise ParseError(f"line {self.line_num}: 'end_hub' is uninitialized")
            if not self.connections:
                raise ParseError(f"line {self.line_num}: 'connections' are uninitialized")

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

    def _set_nb_drones(self, prefix: str, value: str) -> str:
        if self.nb_drones:
            raise ParseError(f"line {self.line_num}: '{prefix}' is duplicated")
        try:
            int_value = int(value)
            # 数値の上限を設けるべきか
            if int_value < 0:
                raise ParseError(f"'{prefix}' should be positive integer")
            return value
        except ValueError as e:
            raise ParseError(f"line {self.line_num}: {e}") from e
        except Exception as e:
            raise ParseError(f"line {self.line_num}: {e}") from e

    def _set_zone_data(self, prefix: str, value: str, metadata: str) -> None:
        if prefix == "start_hub" and not self.start:
            self.start = self._gen_zone_data(value, metadata)
            if self.start.zone_name in self.zones_dict:
                raise ParseError(f"line {self.line_num}: '{self.start.zone_name}' is already exist")
            self.zones_dict[self.start.zone_name] = self.start
        elif prefix == "end_hub" and not self.end:
            self.end = self._gen_zone_data(value, metadata)
            if self.end.zone_name in self.zones_dict:
                raise ParseError(f"line {self.line_num}: '{self.end.zone_name}' is already exist")
            self.zones_dict[self.end.zone_name] = self.end
        elif prefix == "hub":
            new_hub = self._gen_zone_data(value, metadata)
            self.hubs.append(new_hub)
            if new_hub.zone_name in self.zones_dict:
                raise ParseError(f"line {self.line_num}: '{new_hub.zone_name}' is already exist")
            self.zones_dict[new_hub.zone_name] = new_hub
        else:
            raise ParseError(f"line {self.line_num}: '{prefix}' is duplicated")

    def _gen_zone_data(self, value: str, metadata: str) -> Zone:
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
            raise ParseError(f"line {self.line_num}: invalid format use following input format '<prefix>: <zone_name> <x> <y>'")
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
        zones = value.split("-")
        if not zones[0].strip() or not zones[1].strip():
            raise ParseError(f"line {self.line_num}: zone is empty")
        if zones[0][-1].isspace() or zones[1][0].isspace():
            raise ParseError(f"line {self.line_num}: found extra spaces around '-'")
        if zones[0] not in self.zones_dict or zones[1] not in self.zones_dict:
            raise ParseError(f"line {self.line_num}: found uninitialized zone name")
        zones.sort()
        new_pair = (zones[0], zones[1])
        if new_pair in self.connections_list:
            raise ParseError(f"line {self.line_num}: found duplicate connection")
        self.connections_list.append(new_pair)

        if metadata:
            meta_dict = self._split_metadata(meta_dict, metadata, "connection")

        return Connection.model_validate({
                "zone1": self.zones_dict[zones[0]],
                "zone2": self.zones_dict[zones[1]],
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
