#!/usr/bin/env python3

from enum import Enum
from pydantic import BaseModel, Field
# from pydantic import BaseModel, Field, field_validator, model_validator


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

# class HubDefinition(BaseModel):
#     name: str
#     start: int
#     end: int

# class Connection(BaseModel):
