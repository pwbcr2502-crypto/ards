export interface ReviewLog {
  id: number;
  resource_type: 'script_version' | 'task' | string;
  resource_id: number;
  action: 'submit' | 'approve' | 'reject' | 'request_delete' | 'approve_delete' | 'modified' | string;
  actor_id?: number;
  actor?: { id: number; username: string };
  comment?: string;
  old_status?: string;
  new_status?: string;
  created_at: string;
}
