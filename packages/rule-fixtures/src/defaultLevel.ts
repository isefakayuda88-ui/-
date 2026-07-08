import type { LevelConfigDTO, LevelTileDTO } from '@mahjong/contracts';

export const defaultTiles: LevelTileDTO[] = [
  {
    tile_id: 'tile_001',
    layer: 0,
    x: 120,
    y: 120,
    type: 'bamboo_1',
    slot_hash: 'slot_hash_001',
    z_index: 1,
    rotation: 0,
    group_key: 'group_a',
  },
  {
    tile_id: 'tile_002',
    layer: 0,
    x: 210,
    y: 120,
    type: 'bamboo_1',
    slot_hash: 'slot_hash_002',
    z_index: 2,
    rotation: 0,
    group_key: 'group_a',
  },
  {
    tile_id: 'tile_003',
    layer: 1,
    x: 300,
    y: 120,
    type: 'bamboo_1',
    slot_hash: 'slot_hash_003',
    z_index: 3,
    rotation: 0,
    group_key: 'group_a',
  },
];

export const defaultLevelConfig: LevelConfigDTO = {
  level_id: 'local_daily',
  level_version: 'v1',
  checksum: 'local_fixture_checksum',
  rule_profile_id: 'rule_default_v1',
  config_version: 'v1',
  asset_manifest: {},
  tiles: defaultTiles,
};
