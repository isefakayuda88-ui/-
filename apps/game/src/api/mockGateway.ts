import { defaultLevelConfig } from '@mahjong/rule-fixtures';

import type { GameGateway, GameSession } from '../domain/types';

export class MockGameGateway implements GameGateway {
  async login(): Promise<{ user_id: string }> {
    return { user_id: 'local_player' };
  }

  async loadTodayLevel() {
    return {
      level_config: defaultLevelConfig,
      rule_profile: {
        slot_capacity: 7,
        match_count: 3,
        cover_threshold: 0.45,
      },
      config_version: 'v1',
      asset_manifest: {},
    };
  }

  async createSession(userId: string): Promise<GameSession> {
    return {
      session_id: `local_session_${Date.now()}`,
      level_id: defaultLevelConfig.level_id,
      level_version: defaultLevelConfig.level_version,
      seed: 'local_seed',
      token_sig: `${userId}:local_signature`,
      expires_at: new Date(Date.now() + 60 * 60 * 1000).toISOString(),
      status: 'NOT_STARTED',
    };
  }

  async uploadMoveLog(): Promise<unknown> {
    return { accepted: true };
  }
}
