import api from './index';
import { BaseResponse, PaginatedResponse, PaginationParams } from '../types/common';
import { MailSender, MailSenderPayload, MailSenderTestRequest } from '../types/mailSender';

export const mailSenderApi = {
  list: (params?: PaginationParams & { status?: string; search?: string }) => {
    return api.get<any, BaseResponse<PaginatedResponse<MailSender>>>('/mail-senders', { params });
  },

  get: (id: number) => {
    return api.get<any, BaseResponse<MailSender>>(`/mail-senders/${id}`);
  },

  create: (data: MailSenderPayload) => {
    return api.post<any, BaseResponse<MailSender>>('/mail-senders', data);
  },

  update: (id: number, data: MailSenderPayload) => {
    return api.put<any, BaseResponse<MailSender>>(`/mail-senders/${id}`, data);
  },

  delete: (id: number) => {
    return api.delete<any, BaseResponse<void>>(`/mail-senders/${id}`);
  },

  test: (id: number, body: MailSenderTestRequest) => {
    return api.post<any, BaseResponse<any>>(`/mail-senders/${id}/test`, body);
  },
};
