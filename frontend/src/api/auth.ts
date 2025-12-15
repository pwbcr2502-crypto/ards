import api from './index';
import { BaseResponse, LoginRequest, LoginResponse, User } from '../types/common';

export const authApi = {
  login: (data: LoginRequest) => {
    return api.post<any, BaseResponse<LoginResponse>>('/auth/login', data);
  },

  logout: () => {
    return api.post<any, BaseResponse<void>>('/auth/logout');
  },

  getCurrentUser: () => {
    return api.get<any, BaseResponse<User>>('/auth/me');
  },

  refreshToken: () => {
    return api.post<any, BaseResponse<{ access_token: string }>>('/auth/refresh');
  },
};
