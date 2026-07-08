import type { LevelConfigDTO } from '@mahjong/contracts';

export class LevelCache {
  private cached: LevelConfigDTO | null = null;

  save(level: LevelConfigDTO): void {
    this.cached = structuredClone(level);
  }

  read(): LevelConfigDTO | null {
    return this.cached ? structuredClone(this.cached) : null;
  }
}
