from dataclasses import dataclass, field


@dataclass
class TileState:
    tile_id: str
    type: str
    x: float
    y: float
    layer: int
    z_index: int
    slot_hash: str = ""
    width: float = 72
    height: float = 96
    removed: bool = False
    in_slot: bool = False


@dataclass
class SlotState:
    capacity: int
    match_count: int
    tiles: list[TileState] = field(default_factory=list)
    eliminated_tiles: list[TileState] = field(default_factory=list)


@dataclass
class GameSnapshot:
    board: list[TileState]
    slot: SlotState
    history: list["GameSnapshot"] = field(default_factory=list)
    status: str = "CHALLENGING"
