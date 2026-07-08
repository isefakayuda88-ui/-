export interface AdminMetric {
  label: string;
  value: string;
  trend: string;
}

export interface AuditItem {
  action: string;
  operator_id: string;
  resource_type: string;
  created_at: string;
}

export class AdminClient {
  async metrics(): Promise<AdminMetric[]> {
    return [
      { label: '今日关卡', value: '已激活', trend: 'v1' },
      { label: '通关校验', value: '99.2%', trend: 'verified' },
      { label: '广告频控', value: '正常', trend: 'cap ok' },
      { label: '风控命中', value: '3', trend: 'ghost limit' },
    ];
  }

  async auditItems(): Promise<AuditItem[]> {
    return [
      {
        action: 'level_publish',
        operator_id: 'local_admin',
        resource_type: 'level_config',
        created_at: new Date().toISOString(),
      },
    ];
  }
}
