// Task status type - 6 workflow states
export type TaskStatus = 'draft' | 'pending_approval' | 'rejected' | 'active' | 'inactive' | 'pending_delete';

// Task execution status
export type ExecutionStatus = 'success' | 'failed';

export interface ReportTask {
  id: number;
  name: string;
  description?: string;
  script_id: number;
  script_name?: string;
  script_report_period?: string;
  script_target_department?: string;
  script_version_id?: number;
  schedule_type: 'once' | 'daily' | 'weekly' | 'monthly' | 'cron' | 'manual';
  schedule_config: ScheduleConfig;
  parameters?: Record<string, any>;
  export_format: 'csv' | 'excel' | 'pdf';
  email_recipients?: string[];
  recipient_group_ids?: number[];
  email_config?: TaskEmailConfig;
  status: TaskStatus;
  is_active?: boolean;
  last_execution_status?: ExecutionStatus;
  last_execution_time?: string;
  last_run_at?: string;
  next_run_at?: string;
  reviewer_id?: number;
  reviewer_name?: string;
  review_comment?: string;
  reviewed_at?: string;
  submitted_at?: string;
  submitted_by?: number;
  submitted_by_name?: string;
  created_at: string;
  updated_at: string;
  created_by?: number;
  creator_name?: string;
}

// Task statistics response
export interface TaskStats {
  total: number;
  active: number;
  pending_approval: number;
  draft: number;
  rejected: number;
  inactive: number;
  recent_failed: number;
  pending_delete: number;
}

export interface ScheduleConfig {
  cron_expression?: string;
  time?: string; // HH:mm format (legacy, kept for compatibility)
  times?: string[]; // Array of times in HH:mm format (new, supports multiple times)
  day_of_week?: number | number[]; // 0-6 for weekly, supports array
  day_of_month?: number | number[]; // 1-31 for monthly, supports array
  timezone?: string;
}

// Cron template interface
export interface CronTemplate {
  id: string;
  label_zh: string;
  label_en: string;
  cron: string;
  category: 'daily' | 'weekly' | 'monthly' | 'hourly';
}

export interface CreateTaskRequest {
  name: string;
  description?: string;
  script_id: number;
  schedule_type: 'once' | 'daily' | 'weekly' | 'monthly' | 'cron' | 'manual';
  schedule_config: ScheduleConfig;
  parameters?: Record<string, any>;
  export_format: 'csv' | 'excel' | 'pdf';
  email_recipients?: string[];
  recipient_group_ids?: number[];
  status?: TaskStatus;
  mail_template_id?: number;
  email_subject?: string;
  email_body?: string;
}

export interface UpdateTaskRequest {
  name?: string;
  description?: string;
  script_id?: number;
  schedule_type?: 'once' | 'daily' | 'weekly' | 'monthly' | 'cron' | 'manual';
  schedule_config?: ScheduleConfig;
  parameters?: Record<string, any>;
  export_format?: 'csv' | 'excel' | 'pdf';
  email_recipients?: string[];
  recipient_group_ids?: number[];
  status?: TaskStatus;
  mail_template_id?: number;
  email_subject?: string;
  email_body?: string;
}

export interface TaskEmailConfigPayload {
  recipients: string;
  cc_recipients?: string;
  subject_template: string;
  body_template: string;
  send_on_success?: boolean;
  send_on_failure?: boolean;
  is_enabled?: boolean;
  recipient_group_id?: number;
  cc_group_id?: number;
  mail_template_id?: number;
  to_group_ids?: number[];
  cc_group_ids?: number[];
  mail_sender_id?: number;
}

export interface TaskExecution {
  id: number;
  task_id: number;
  task_name?: string;
  report_period?: string;
  target_department?: string;
  status: 'pending' | 'running' | 'success' | 'failed' | 'cancelled';
  started_at?: string;
  completed_at?: string;
  duration?: number;
  rows_affected?: number;
  error_message?: string;
  export_file_path?: string;
  created_at: string;
}

export interface TaskEmailConfig {
  id: number;
  recipients: string;
  cc_recipients?: string;
  subject_template: string;
  body_template?: string;
  to_group_names?: string[];
  cc_group_names?: string[];
  mail_sender_name?: string;
  mail_sender_email?: string;
  mail_template_id?: number;
}
