export interface RewardResult {
  requestId: string;
  completed: boolean;
}

export class RewardedAdAdapter {
  async show(adUnit: string): Promise<RewardResult> {
    return {
      requestId: `${adUnit}_${Date.now()}`,
      completed: true,
    };
  }
}
