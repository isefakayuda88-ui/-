import type { GameStatus } from '../domain/types';

export function modalCopyForStatus(status: GameStatus): string | null {
  if (status === 'DYING') {
    return '底槽已满，等待复活策略';
  }
  if (status === 'SUCCESS') {
    return '通关校验已通过';
  }
  if (status === 'REVIEW_FAILED') {
    return '服务端重放未通过';
  }
  return null;
}
