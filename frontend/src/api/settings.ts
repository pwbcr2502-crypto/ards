import api from './index';

export interface SmtpConfigPayload {
  host: string;
  port: number;
  username: string;
  password?: string;
  from_email: string;
  from_name: string;
  use_tls: boolean;
}

export interface DefaultSenderResponse {
  id: number;
  name: string;
  email: string;
  display_name?: string;
  smtp_host?: string;
  smtp_port?: number;
  is_active: boolean;
  is_default: boolean;
}

export const getSmtpConfig = () => api.get<any, SmtpConfigPayload>('/settings/smtp');

export const updateSmtpConfig = (payload: SmtpConfigPayload) => api.put('/settings/smtp', payload);

export const testSmtpConfig = (payload: SmtpConfigPayload) => api.post('/settings/smtp/test', payload);

export const getDefaultSender = () => api.get<any, DefaultSenderResponse | null>('/settings/default-sender');

export const setDefaultSender = (senderId: number) =>
  api.put<any, DefaultSenderResponse>('/settings/default-sender', { sender_id: senderId });
