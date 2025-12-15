export type ReportPeriod = 'daily' | 'weekly' | 'semi_monthly' | 'monthly' | 'quarterly' | 'annual' | 'other';
export type TargetDepartment = 'business' | 'finance' | 'compliance' | 'risk' | 'internal_audit' | 'other';
export type ScriptVersionStatus = 'draft' | 'pending_review' | 'approved' | 'rejected' | 'disabled';

export interface ScriptVersion {
  id: number;
  script_id: number;
  version: number;
  sql_content: string;
  change_description?: string;
  status: ScriptVersionStatus;
  reviewer_id?: number;
  reviewer_name?: string;
  review_comment?: string;
  reviewed_at?: string;
  submitted_at?: string;
  submitted_by?: number;
  submitted_by_name?: string;
  created_at: string;
  created_by?: number;
  created_by_name?: string;
}

export interface SQLScript {
  id: number;
  name: string;
  description?: string;
  sql_content: string;
  datasource_id: number;
  datasource_name?: string;
  report_period?: ReportPeriod;
  target_department?: TargetDepartment;
  parameters?: ScriptParameter[];
  is_active: boolean;
  current_version: number;
  versions?: ScriptVersion[];
  created_at: string;
  updated_at: string;
  created_by?: number;
  task_count?: number;  // Number of tasks using this script
}

export interface ScriptParameter {
  name: string;
  type: 'string' | 'number' | 'date' | 'datetime' | 'boolean';
  default_value?: string;
  required: boolean;
  description?: string;
}

export interface CreateScriptRequest {
  name: string;
  description?: string;
  sql_content: string;
  datasource_id: number;
  report_period?: ReportPeriod;
  target_department?: TargetDepartment;
  parameters?: ScriptParameter[];
  status?: 'active' | 'draft';
}

export interface UpdateScriptRequest {
  name?: string;
  description?: string;
  sql_content?: string;
  datasource_id?: number;
  report_period?: ReportPeriod;
  target_department?: TargetDepartment;
  parameters?: ScriptParameter[];
  status?: 'active' | 'draft' | 'disabled';
}

export interface TestScriptRequest {
  sql_content: string;
  datasource_id: number;
  parameters?: Record<string, any>;
}
