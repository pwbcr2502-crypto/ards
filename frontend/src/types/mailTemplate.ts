export interface MailTemplate {
  id: number;
  name: string;
  description?: string;
  subject_template: string;
  body_template: string;
  is_active: boolean;
  compress_enabled?: boolean;
  compress_format?: 'zip';
  encrypt_enabled?: boolean;
  encrypt_password?: string;
  encrypt_hint?: string;
  created_at: string;
  updated_at: string;
}

export interface MailTemplatePayload {
  name: string;
  description?: string;
  subject_template: string;
  body_template: string;
  is_active?: boolean;
  compress_enabled?: boolean;
  compress_format?: 'zip';
  encrypt_enabled?: boolean;
  encrypt_password?: string;
  encrypt_hint?: string;
}
