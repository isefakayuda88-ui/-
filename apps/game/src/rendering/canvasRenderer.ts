import type { GameState, TileView } from '../domain/types';
import type { TileSkin } from '../assets/skinLoader';
import { canClickTile } from '../rules/coverDetector';

export class CanvasBoardRenderer {
  constructor(
    private readonly canvas: HTMLCanvasElement,
    private readonly skin: TileSkin,
  ) {}

  draw(state: GameState): void {
    const context = this.canvas.getContext('2d');
    if (!context) {
      return;
    }
    context.clearRect(0, 0, this.canvas.width, this.canvas.height);
    context.fillStyle = '#14213d';
    context.fillRect(0, 0, this.canvas.width, this.canvas.height);
    state.tiles
      .filter((tile) => !tile.removed && !tile.inSlot)
      .sort((left, right) => left.z_index - right.z_index)
      .forEach((tile) => this.drawTile(context, tile, state));
  }

  hitTest(state: GameState, clientX: number, clientY: number): TileView | null {
    const rect = this.canvas.getBoundingClientRect();
    const x = ((clientX - rect.left) / rect.width) * this.canvas.width;
    const y = ((clientY - rect.top) / rect.height) * this.canvas.height;
    return (
      [...state.tiles]
        .filter((tile) => !tile.removed && !tile.inSlot)
        .sort((left, right) => right.z_index - left.z_index)
        .find(
          (tile) =>
            x >= tile.x && x <= tile.x + tile.width && y >= tile.y && y <= tile.y + tile.height,
        ) ?? null
    );
  }

  private drawTile(context: CanvasRenderingContext2D, tile: TileView, state: GameState): void {
    const clickable = canClickTile(tile, state.tiles, state.config.coverThreshold);
    context.save();
    context.translate(tile.x + tile.width / 2, tile.y + tile.height / 2);
    context.rotate(((tile.rotation ?? 0) * Math.PI) / 180);
    context.fillStyle = tile.highlighted || clickable ? this.skin.background : '#94a3b8';
    context.strokeStyle = tile.highlighted ? this.skin.highlight : '#334155';
    context.lineWidth = tile.highlighted ? 4 : 2;
    context.fillRect(-tile.width / 2, -tile.height / 2, tile.width, tile.height);
    context.strokeRect(-tile.width / 2, -tile.height / 2, tile.width, tile.height);
    context.fillStyle = this.skin.text;
    context.font = 'bold 15px sans-serif';
    context.textAlign = 'center';
    context.fillText(tile.type.replace('_', ' '), 0, 4);
    context.restore();
  }
}
