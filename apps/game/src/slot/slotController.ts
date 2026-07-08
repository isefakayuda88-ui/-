import type { GameState, TileView } from '../domain/types';

export class SlotController {
  constructor(private readonly state: GameState) {}

  applyClick(tile: TileView): TileView[] {
    if (tile.removed || tile.inSlot) {
      return [];
    }
    tile.inSlot = true;
    this.state.slot.push(tile);
    const eliminated = this.eliminateMatches(tile.type);
    if (this.state.slot.length >= this.state.config.slotCapacity) {
      this.state.status = 'DYING';
    }
    return eliminated;
  }

  eliminateMatches(type: string): TileView[] {
    const matches = this.state.slot.filter((tile) => tile.type === type);
    if (matches.length < this.state.config.matchCount) {
      return [];
    }
    const removed = matches.slice(0, this.state.config.matchCount);
    for (const tile of removed) {
      tile.removed = true;
      tile.inSlot = false;
      this.state.slot = this.state.slot.filter((candidate) => candidate.tile_id !== tile.tile_id);
      this.state.eliminated.push(tile);
    }
    return removed;
  }
}
