export interface ReportCardData {
  title: string;
  score: number;
  province?: string | null;
  templateId: string;
}

export function createReportCardData(score: number, province?: string | null): ReportCardData {
  return {
    title: '今日闯关战报',
    score,
    province,
    templateId: 'daily_report_v1',
  };
}
