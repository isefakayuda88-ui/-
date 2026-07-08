import type { GameGateway, GameState, TileView } from '../domain/types';

export function createInitialState(): GameState {
  return {
    status: 'BOOTING',
    userId: null,
    level: null,
    session: null,
    config: {
      slotCapacity: 7,
      matchCount: 3,
      coverThreshold: 0.45,
    },
    tiles: [],
    slot: [],
    eliminated: [],
    moves: [],
    loading: false,
    error: null,
  };
}

export class GameStore {
  readonly state: GameState = createInitialState();

  constructor(private readonly gateway: GameGateway) {}

  async boot(): Promise<void> {
    this.state.loading = true;
    try {
      const user = await this.gateway.login();
      const today = await this.gateway.loadTodayLevel();
      const session = await this.gateway.createSession(user.user_id);
      this.state.userId = user.user_id;
      this.state.level = today.level_config;
      this.state.session = session;
      this.state.config = {
        slotCapacity: today.rule_profile.slot_capacity,
        matchCount: today.rule_profile.match_count,
        coverThreshold: today.rule_profile.cover_threshold,
      };
      this.state.tiles = today.level_config.tiles.map(toTileView);
      this.state.status = 'CHALLENGING';
      this.state.error = null;
    } catch (error) {
      this.state.status = 'FAILED';
      this.state.error = error instanceof Error ? error.message : 'boot failed';
    } finally {
      this.state.loading = false;
    }
  }
}

export function toTileView(tile: TileView): TileView;
export function toTileView(
  tile: Omit<TileView, 'width' | 'height' | 'removed' | 'inSlot' | 'highlighted'>,
): TileView;
export function toTileView(tile: Partial<TileView> & { tile_id: string; type: string }): TileView {
  return {
    tile_id: tile.tile_id,
    layer: tile.layer ?? 0,
    x: tile.x ?? 0,
    y: tile.y ?? 0,
    type: tile.type,
    slot_hash: tile.slot_hash ?? '',
    z_index: tile.z_index ?? 0,
    rotation: tile.rotation ?? 0,
    group_key: tile.group_key,
    width: tile.width ?? 72,
    height: tile.height ?? 96,
    removed: tile.removed ?? false,
    inSlot: tile.inSlot ?? false,
    highlighted: tile.highlighted ?? false,
  };
}
