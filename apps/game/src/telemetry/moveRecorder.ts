import type { MoveLogDTO } from '@mahjong/contracts';

import type { GameState, TileView } from '../domain/types';

export class MoveRecorder {
  constructor(private readonly state: GameState) {}

  recordClick(tile: TileView): MoveLogDTO {
    const move: MoveLogDTO = {
      move_id: `move_${this.state.moves.length + 1}`,
      session_id: this.state.session?.session_id ?? 'local_session',
      action: 'click',
      client_seq: this.state.moves.length + 1,
      tile_id: tile.tile_id,
      layer: tile.layer,
      x: tile.x,
      y: tile.y,
      type: tile.type,
      slot_hash: tile.slot_hash,
      created_at_ms: Date.now(),
      payload: {},
    };
    this.state.moves.push(move);
    return move;
  }
}
