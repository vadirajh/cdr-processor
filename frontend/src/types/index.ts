export interface UsageRecord {
  id: number;
  record_id: number;
  mnc: number | null;
  bytes_used: number;
  dmcc: string | null;
  cellid: number | null;
  ip: string | null;
}

export interface UploadResponse {
  message: string;
  records_processed: number;
  records: UsageRecord[];
}
