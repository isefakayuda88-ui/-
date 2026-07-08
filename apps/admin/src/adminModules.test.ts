import { describe, expect, it } from 'vitest';

import { AdminClient } from './api/adminClient';

describe('admin front-end modules', () => {
  it('loads dashboard metrics for operations views', async () => {
    const metrics = await new AdminClient().metrics();

    expect(metrics.map((item) => item.label)).toContain('今日关卡');
    expect(metrics.map((item) => item.label)).toContain('风控命中');
  });
});
