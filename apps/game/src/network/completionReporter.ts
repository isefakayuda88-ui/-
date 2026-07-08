import type { GameGateway, GameState } from '../domain/types';

export class CompletionReporter {
  constructor(
    private readonly state: GameState,
    private readonly gateway: GameGateway,
  ) {}

  async submit(): Promise<void> {
    if (!this.state.session) {
      throw new Error('session missing');
    }
    this.state.status = 'VERIFYING';
    await this.gateway.uploadMoveLog(
      this.state.session.session_id,
      `client_${this.state.session.session_id}_${this.state.moves.length}`,
      this.state.moves,
    );
    this.state.status = 'SUCCESS';
  }
}
