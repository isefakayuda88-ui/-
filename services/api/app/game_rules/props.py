from copy import deepcopy

from services.api.app.game_rules.models import GameSnapshot


def apply_remove_three(snapshot: GameSnapshot, tile_type: str) -> GameSnapshot:
    next_snapshot = deepcopy(snapshot)
    next_snapshot.history.append(deepcopy(snapshot))
    removed = 0
    remaining = []
    for tile in next_snapshot.board:
        if tile.type == tile_type and removed < next_snapshot.slot.match_count:
            tile.removed = True
            next_snapshot.slot.eliminated_tiles.append(tile)
            removed += 1
        else:
            remaining.append(tile)
    next_snapshot.board = remaining
    return next_snapshot


def apply_undo(snapshot: GameSnapshot) -> GameSnapshot:
    if not snapshot.history:
        return snapshot
    return snapshot.history[-1]


def apply_shuffle(snapshot: GameSnapshot) -> GameSnapshot:
    next_snapshot = deepcopy(snapshot)
    next_snapshot.history.append(deepcopy(snapshot))
    next_snapshot.board = sorted(next_snapshot.board, key=lambda tile: (tile.type, tile.tile_id))
    return next_snapshot


def apply_revive(snapshot: GameSnapshot) -> GameSnapshot:
    next_snapshot = deepcopy(snapshot)
    next_snapshot.history.append(deepcopy(snapshot))
    next_snapshot.status = "CHALLENGING"
    return next_snapshot
