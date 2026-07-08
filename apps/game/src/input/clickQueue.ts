export class ClickQueue {
  private readonly pending = new Set<string>();

  enqueue(tileId: string): boolean {
    if (this.pending.has(tileId)) {
      return false;
    }
    this.pending.add(tileId);
    return true;
  }

  finish(tileId: string): void {
    this.pending.delete(tileId);
  }
}
