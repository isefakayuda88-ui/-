import type { ConfigBundleDTO, LevelConfigDTO, MoveLogDTO } from './generated';

export interface ApiEnvelope<T> {
  trace_id?: string;
  data: T;
}

export interface LoginResult {
  access_token: string;
  refresh_token: string;
  user_profile: {
    user_id: string;
    nickname: string;
    avatar_url?: string | null;
    province?: string | null;
    province_source: string;
  };
}

export interface GameSessionDTO {
  session_id: string;
  level_id: string;
  level_version: string;
  seed: string;
  token_sig: string;
  expires_at: string;
  status: string;
}

export interface TodayLevelDTO {
  level_config: LevelConfigDTO;
  rule_profile: {
    slot_capacity: number;
    match_count: number;
    cover_threshold: number;
  };
  config_version: string;
  asset_manifest: Record<string, unknown>;
}

export interface LeaderboardDTO {
  items: Array<{
    user_id: string;
    score: number;
    elapsed_ms: number;
    verified: boolean;
    ghosted: boolean;
    province?: string | null;
  }>;
}

export interface GameApiClient {
  loginWithWechatCode(code: string): Promise<LoginResult>;
  getConfigBundle(namespace: string): Promise<ConfigBundleDTO>;
  getTodayLevel(date?: string): Promise<TodayLevelDTO>;
  createSession(userId: string): Promise<GameSessionDTO>;
  uploadMoveLog(sessionId: string, requestId: string, moves: MoveLogDTO[]): Promise<unknown>;
  getTodayLeaderboard(): Promise<LeaderboardDTO>;
  postEvents(
    events: Array<{ event_name: string; event_payload: Record<string, unknown> }>,
  ): Promise<unknown>;
}

export function createApiClient(baseUrl: string, fetcher: typeof fetch = fetch): GameApiClient {
  const request = async <T>(path: string, init?: RequestInit): Promise<T> => {
    const response = await fetcher(`${baseUrl}${path}`, {
      headers: {
        'content-type': 'application/json',
        ...(init?.headers ?? {}),
      },
      ...init,
    });
    const payload = (await response.json()) as ApiEnvelope<T> & { error?: { message: string } };
    if (!response.ok) {
      throw new Error(payload.error?.message ?? `Request failed: ${response.status}`);
    }
    return payload.data;
  };

  return {
    loginWithWechatCode(code) {
      return request<LoginResult>('/api/v1/auth/wechat-login', {
        method: 'POST',
        body: JSON.stringify({ code }),
      });
    },
    getConfigBundle(namespace) {
      return request<ConfigBundleDTO>(
        `/api/v1/config/bundle?namespace=${encodeURIComponent(namespace)}`,
      );
    },
    getTodayLevel(date) {
      const query = date ? `?date=${encodeURIComponent(date)}` : '';
      return request<TodayLevelDTO>(`/api/v1/game/today-level${query}`);
    },
    createSession(userId) {
      return request<GameSessionDTO>('/api/v1/game/sessions', {
        method: 'POST',
        body: JSON.stringify({ user_id: userId }),
      });
    },
    uploadMoveLog(sessionId, requestId, moves) {
      return request<unknown>(`/api/v1/game/sessions/${sessionId}/move-log`, {
        method: 'POST',
        body: JSON.stringify({ request_id: requestId, moves }),
      });
    },
    getTodayLeaderboard() {
      return request<LeaderboardDTO>('/api/v1/leaderboards/today');
    },
    postEvents(events) {
      return request<unknown>('/api/v1/events/batch', {
        method: 'POST',
        body: JSON.stringify({ events }),
      });
    },
  };
}
