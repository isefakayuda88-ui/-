export class OpenDataAdapter {
  pushFriendRankSnapshot(payload: Record<string, unknown>): Record<string, unknown> {
    return {
      status: 'queued',
      channel: 'wechat_open_data_placeholder',
      payload,
    };
  }
}
