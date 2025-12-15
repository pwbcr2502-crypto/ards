import api from './index';
import { BaseResponse, PaginatedResponse, PaginationParams } from '../types/common';
import { MailTemplate, MailTemplatePayload } from '../types/mailTemplate';

export const mailTemplateApi = {
  list: (params?: PaginationParams & { search?: string; is_active?: boolean }) => {
    return api.get<any, BaseResponse<PaginatedResponse<MailTemplate>>>('/mail-templates', { params });
  },

  get: (id: number) => {
    return api.get<any, BaseResponse<MailTemplate>>(`/mail-templates/${id}`);
  },

  create: (data: MailTemplatePayload) => {
    return api.post<any, BaseResponse<MailTemplate>>('/mail-templates', data);
  },

  update: (id: number, data: Partial<MailTemplatePayload>) => {
    return api.put<any, BaseResponse<MailTemplate>>(`/mail-templates/${id}`, data);
  },

  delete: (id: number) => {
    return api.delete<any, BaseResponse<void>>(`/mail-templates/${id}`);
  },
};
