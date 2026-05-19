export interface HistoricalTerm {
  "Term Eff Dt": string;
  "Term Exp Dt": string;
  "Paid Loss": string;
  "Case Reserves": string;
  "Total Incurred w/ Paid ALAE": string;
}

export interface LOBData {
  Historical_Terms: HistoricalTerm[];
  Analysis?: {
    Trend_Analysis?: string;
    Open_Claims_Count?: number;
    Total_Claims_Count?: number;
    [key: string]: unknown;
  };
}

export interface LossRunData {
  "Carrier Name": string;
  "Valuation Date": string;
  "LOB_Data": {
    [key: string]: LOBData;
  };
}

export interface AWSConfig {
  accessKeyId: string;
  secretAccessKey: string;
  region: string;
  bucketName: string;
}

export interface DriverComparisonRow {
  "Driver#": number;
  "First Name": string;
  "Last Name": string;
  "License No.": string;
  "State": string;
  "Driver status": string;
}

export interface MvrComparisonCounts {
  renewal_rows: number;
  matched: number;
  added: number;
  deleted: number;
}

export interface MvrComparisonResponse {
  source_file_name: string;
  counts: MvrComparisonCounts;
  dropped_columns: string[];
  report_rows: DriverComparisonRow[];
  excel_file_name: string;
  excel_base64: string;
}
