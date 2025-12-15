import api from './index';
import { BaseResponse, PaginatedResponse, PaginationParams } from '../types/common';
import {
  Recipient,
  CreateRecipientRequest,
  UpdateRecipientRequest,
  RecipientGroup,
  CreateRecipientGroupRequest,
  UpdateRecipientGroupRequest
} from '../types/recipient';

export const recipientApi = {
  list: (params?: PaginationParams & { status?: string; search?: string; usage?: 'to' | 'cc' | 'both' }) => {
    return api.get<any, BaseResponse<PaginatedResponse<Recipient>>>('/recipients', { params });
  },

  get: (id: number) => {
    return api.get<any, BaseResponse<Recipient>>(`/recipients/${id}`);
  },

  create: (data: CreateRecipientRequest) => {
    return api.post<any, BaseResponse<Recipient>>('/recipients', data);
  },

  update: (id: number, data: UpdateRecipientRequest) => {
    return api.put<any, BaseResponse<Recipient>>(`/recipients/${id}`, data);
  },

  delete: (id: number) => {
    return api.delete<any, BaseResponse<void>>(`/recipients/${id}`);
  },
};

export const recipientGroupApi = {
  list: (params?: PaginationParams & { status?: string; search?: string; usage?: 'to' | 'cc' | 'both' }) => {
    return api.get<any, BaseResponse<PaginatedResponse<RecipientGroup>>>('/recipient-groups', { params });
  },

  get: (id: number) => {
    return api.get<any, BaseResponse<RecipientGroup>>(`/recipient-groups/${id}`);
  },

  create: (data: CreateRecipientGroupRequest) => {
    return api.post<any, BaseResponse<RecipientGroup>>('/recipient-groups', data);
  },

  update: (id: number, data: UpdateRecipientGroupRequest) => {
    return api.put<any, BaseResponse<RecipientGroup>>(`/recipient-groups/${id}`, data);
  },

  delete: (id: number) => {
    return api.delete<any, BaseResponse<void>>(`/recipient-groups/${id}`);
  },
};
