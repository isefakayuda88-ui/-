export class AnimationScheduler {
  private queue: Array<() => void> = [];

  schedule(callback: () => void): void {
    this.queue.push(callback);
  }

  flush(): number {
    const current = [...this.queue];
    this.queue = [];
    current.forEach((callback) => callback());
    return current.length;
  }
}
