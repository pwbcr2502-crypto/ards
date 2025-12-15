import api from './index';
import { BaseResponse, PaginatedResponse, PaginationParams } from '../types/common';
import { DataSource, CreateDataSourceRequest, UpdateDataSourceRequest, TestConnectionRequest } from '../types/datasource';

export const datasourceApi = {
  list: (params?: PaginationParams & { status?: string; search?: string }) => {
    return api.get<any, BaseResponse<PaginatedResponse<DataSource>>>('/datasources', { params });
  },

  get: (id: number) => {
    return api.get<any, BaseResponse<DataSource>>(`/datasources/${id}`);
  },

  create: (data: CreateDataSourceRequest) => {
    return api.post<any, BaseResponse<DataSource>>('/datasources', data);
  },

  update: (id: number, data: UpdateDataSourceRequest) => {
    return api.put<any, BaseResponse<DataSource>>(`/datasources/${id}`, data);
  },

  delete: (id: number) => {
    return api.delete<any, BaseResponse<void>>(`/datasources/${id}`);
  },

  testConnection: (data: TestConnectionRequest) => {
    return api.post<any, BaseResponse<{ success: boolean; message: string }>>('/datasources/test-connection', data);
  },

  testById: (id: number, password?: string) => {
    const data = password ? { password } : undefined;
    return api.post<any, BaseResponse<{ success: boolean; message: string }>>(`/datasources/${id}/test`, data);
  },
};
