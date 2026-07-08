import type { TileView } from '../domain/types';

export function canClickTile(tile: TileView, board: TileView[], coverThreshold: number): boolean {
  if (tile.removed || tile.inSlot) {
    return false;
  }
  const area = tile.width * tile.height;
  const covered = board
    .filter((other) => other.tile_id !== tile.tile_id && !other.removed && !other.inSlot)
    .filter((other) => other.layer > tile.layer)
    .reduce((sum, other) => sum + overlapArea(tile, other), 0);
  return covered / area <= coverThreshold;
}

function overlapArea(left: TileView, right: TileView): number {
  const xOverlap = Math.max(
    0,
    Math.min(left.x + left.width, right.x + right.width) - Math.max(left.x, right.x),
  );
  const yOverlap = Math.max(
    0,
    Math.min(left.y + left.height, right.y + right.height) - Math.max(left.y, right.y),
  );
  return xOverlap * yOverlap;
}
