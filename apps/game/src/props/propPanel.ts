import type { GameState, TileView } from '../domain/types';

export class PropPanelController {
  private used = new Set<string>();

  removeThree(state: GameState, type: string): TileView[] {
    if (this.used.has('remove_three')) {
      return [];
    }
    this.used.add('remove_three');
    const removed = state.tiles.filter((tile) => tile.type === type && !tile.removed).slice(0, 3);
    removed.forEach((tile) => {
      tile.removed = true;
      state.eliminated.push(tile);
    });
    return removed;
  }
}
