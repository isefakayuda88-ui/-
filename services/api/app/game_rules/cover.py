from services.api.app.game_rules.models import TileState


class CoverDetector:
    @staticmethod
    def can_click(tile: TileState, board: list[TileState], cover_threshold: float) -> bool:
        if tile.removed or tile.in_slot:
            return False

        tile_area = tile.width * tile.height
        covered_area = 0.0
        for other in board:
            if other.tile_id == tile.tile_id or other.removed or other.in_slot:
                continue
            if other.layer <= tile.layer:
                continue
            covered_area += rectangle_overlap_area(tile, other)

        return covered_area / tile_area <= cover_threshold


def rectangle_overlap_area(left: TileState, right: TileState) -> float:
    x_overlap = max(0.0, min(left.x + left.width, right.x + right.width) - max(left.x, right.x))
    y_overlap = max(0.0, min(left.y + left.height, right.y + right.height) - max(left.y, right.y))
    return x_overlap * y_overlap
