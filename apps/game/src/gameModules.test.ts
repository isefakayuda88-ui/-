import { describe, expect, it } from 'vitest';

import { ClickQueue } from './input/clickQueue';
import { canClickTile } from './rules/coverDetector';
import { SlotController } from './slot/slotController';
import { createInitialState, toTileView } from './state/gameStore';
import { MoveRecorder } from './telemetry/moveRecorder';

describe('game front-end modules', () => {
  it('detects covered tiles before clicks', () => {
    const low = toTileView({ tile_id: 'low', type: 'bamboo_1', x: 0, y: 0, layer: 0, z_index: 0 });
    const high = toTileView({
      tile_id: 'high',
      type: 'bamboo_2',
      x: 0,
      y: 0,
      layer: 1,
      z_index: 1,
    });

    expect(canClickTile(low, [low, high], 0.2)).toBe(false);
    expect(canClickTile(high, [low, high], 0.2)).toBe(true);
  });

  it('deduplicates rapid repeated clicks', () => {
    const queue = new ClickQueue();
    expect(queue.enqueue('tile_1')).toBe(true);
    expect(queue.enqueue('tile_1')).toBe(false);
    queue.finish('tile_1');
    expect(queue.enqueue('tile_1')).toBe(true);
  });

  it('records slot elimination and replay fields', () => {
    const state = createInitialState();
    state.session = {
      session_id: 'session',
      level_id: 'level',
      level_version: 'v1',
      seed: 'seed',
      token_sig: 'sig',
      expires_at: new Date(Date.now() + 1000).toISOString(),
      status: 'CHALLENGING',
    };
    state.tiles = [0, 1, 2].map((index) =>
      toTileView({
        tile_id: `tile_${index}`,
        type: 'bamboo_1',
        x: index * 80,
        y: 0,
        layer: 0,
        z_index: index,
        slot_hash: `slot_${index}`,
      }),
    );

    const recorder = new MoveRecorder(state);
    const slot = new SlotController(state);
    for (const tile of state.tiles) {
      recorder.recordClick(tile);
      slot.applyClick(tile);
    }

    expect(state.slot).toHaveLength(0);
    expect(state.eliminated).toHaveLength(3);
    expect(state.moves[0]).toMatchObject({
      tile_id: 'tile_0',
      layer: 0,
      x: 0,
      y: 0,
      type: 'bamboo_1',
      slot_hash: 'slot_0',
    });
  });
});
