import type { LeaderboardDTO } from '@mahjong/contracts';

export function emptyLeaderboard(): LeaderboardDTO {
  return { items: [] };
}
