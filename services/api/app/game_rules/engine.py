from services.api.app.game_rules.cover import CoverDetector
from services.api.app.game_rules.models import GameSnapshot, TileState
from services.api.app.game_rules.slot import SlotBuffer


class RuleEngine:
    def __init__(self, cover_threshold: float) -> None:
        self.cover_threshold = cover_threshold

    def apply_click(self, snapshot: GameSnapshot, tile_id: str) -> GameSnapshot:
        tile = self._find_tile(snapshot.board, tile_id)
        if not CoverDetector.can_click(tile, snapshot.board, self.cover_threshold):
            raise ValueError(f"tile is covered: {tile_id}")
        SlotBuffer(snapshot.slot).apply_click(tile)
        return snapshot

    @staticmethod
    def _find_tile(board: list[TileState], tile_id: str) -> TileState:
        for tile in board:
            if tile.tile_id == tile_id and not tile.removed and not tile.in_slot:
                return tile
        raise ValueError(f"tile not found: {tile_id}")
