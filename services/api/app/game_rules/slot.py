from collections import Counter

from services.api.app.game_rules.models import SlotState, TileState


class SlotBuffer:
    def __init__(self, state: SlotState) -> None:
        self.state = state

    def apply_click(self, tile: TileState) -> SlotState:
        if tile.removed or tile.in_slot:
            raise ValueError(f"tile already consumed: {tile.tile_id}")

        tile.in_slot = True
        self.state.tiles.append(tile)
        self.eliminate_matches()
        if len(self.state.tiles) > self.state.capacity:
            raise ValueError("slot capacity exceeded")
        return self.state

    def eliminate_matches(self) -> list[TileState]:
        counts = Counter(tile.type for tile in self.state.tiles)
        eliminated: list[TileState] = []
        for tile_type, count in counts.items():
            if count < self.state.match_count:
                continue

            matched = [tile for tile in self.state.tiles if tile.type == tile_type][
                : self.state.match_count
            ]
            for tile in matched:
                tile.removed = True
                tile.in_slot = False
                self.state.tiles.remove(tile)
            self.state.eliminated_tiles.extend(matched)
            eliminated.extend(matched)
        return eliminated
