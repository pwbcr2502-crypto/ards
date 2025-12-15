export interface MailSender {
  id: number;
  name: string;
  email: string;
  display_name?: string;
  reply_to?: string;
  smtp_host?: string;
  smtp_port?: number;
  smtp_username?: string;
  use_tls: boolean;
  is_active: boolean;
  is_default: boolean;
  has_password: boolean;  // Indicates if SMTP password is configured
  remark?: string;
  created_at: string;
  updated_at: string;
}

export interface MailSenderPayload {
  name: string;
  email: string;
  display_name?: string;
  reply_to?: string;
  smtp_host?: string;
  smtp_port?: number;
  smtp_username?: string;
  smtp_password?: string;
  use_tls?: boolean;
  is_active?: boolean;
  is_default?: boolean;
  remark?: string;
}

export interface MailSenderTestRequest {
  to_email: string;
}
