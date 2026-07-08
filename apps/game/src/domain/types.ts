import type { LevelConfigDTO, LevelTileDTO, MoveLogDTO, TodayLevelDTO } from '@mahjong/contracts';

export type GameStatus =
  | 'BOOTING'
  | 'NOT_STARTED'
  | 'GUIDE_LEVEL'
  | 'CHALLENGING'
  | 'DYING'
  | 'VERIFYING'
  | 'SUCCESS'
  | 'FAILED'
  | 'REVIEW_FAILED';

export interface TileView extends LevelTileDTO {
  width: number;
  height: number;
  removed: boolean;
  inSlot: boolean;
  highlighted: boolean;
}

export interface GameConfig {
  slotCapacity: number;
  matchCount: number;
  coverThreshold: number;
}

export interface GameSession {
  session_id: string;
  level_id: string;
  level_version: string;
  seed: string;
  token_sig: string;
  expires_at: string;
  status: string;
}

export interface GameState {
  status: GameStatus;
  userId: string | null;
  level: LevelConfigDTO | null;
  session: GameSession | null;
  config: GameConfig;
  tiles: TileView[];
  slot: TileView[];
  eliminated: TileView[];
  moves: MoveLogDTO[];
  loading: boolean;
  error: string | null;
}

export type GameGateway = {
  login(): Promise<{ user_id: string }>;
  loadTodayLevel(): Promise<TodayLevelDTO>;
  createSession(userId: string): Promise<GameSession>;
  uploadMoveLog(sessionId: string, requestId: string, moves: MoveLogDTO[]): Promise<unknown>;
};
