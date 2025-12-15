import api from './index';
import { BaseResponse, PaginatedResponse, PaginationParams } from '../types/common';
import {
  UserDetail,
  CreateUserRequest,
  UpdateUserRequest,
  ResetPasswordRequest,
  Role,
  UpdateRoleMenusRequest
} from '../types/user';

export const userApi = {
  list: (params?: PaginationParams & { status?: string; search?: string; role_id?: number }) => {
    return api.get<any, BaseResponse<PaginatedResponse<UserDetail>>>('/users', { params });
  },

  get: (id: number) => {
    return api.get<any, BaseResponse<UserDetail>>(`/users/${id}`);
  },

  create: (data: CreateUserRequest) => {
    return api.post<any, BaseResponse<UserDetail>>('/users', data);
  },

  update: (id: number, data: UpdateUserRequest) => {
    return api.put<any, BaseResponse<UserDetail>>(`/users/${id}`, data);
  },

  delete: (id: number) => {
    return api.delete<any, BaseResponse<void>>(`/users/${id}`);
  },

  resetPassword: (id: number, data: ResetPasswordRequest) => {
    return api.post<any, BaseResponse<void>>(`/users/${id}/reset-password`, data);
  },

  enable: (id: number) => {
    return api.post<any, BaseResponse<UserDetail>>(`/users/${id}/enable`);
  },

  disable: (id: number) => {
    return api.post<any, BaseResponse<UserDetail>>(`/users/${id}/disable`);
  },
};

export const roleApi = {
  list: () => {
    return api.get<any, Role[]>('/roles');
  },

  get: (id: number) => {
    return api.get<any, BaseResponse<Role>>(`/roles/${id}`);
  },

  update: (id: number, data: { description?: string }) => {
    return api.put<any, BaseResponse<Role>>(`/roles/${id}`, data);
  },

  updateMenus: (id: number, data: UpdateRoleMenusRequest) => {
    return api.put<any, BaseResponse<Role>>(`/roles/${id}/menus`, data);
  },
};

export const menuApi = {
  getTree: () => {
    return api.get<any, any>('/menus');
  },
};
