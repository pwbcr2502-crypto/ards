import api from './index';
import { BaseResponse, PaginatedResponse, PaginationParams } from '../types/common';
import { SQLScript, ScriptVersion, CreateScriptRequest, UpdateScriptRequest, TestScriptRequest } from '../types/script';

export const scriptApi = {
  list: (params?: PaginationParams & {
    status?: string;
    search?: string;
    datasource_id?: number;
    report_period?: string;
    target_department?: string;
  }) => {
    return api.get<any, BaseResponse<PaginatedResponse<SQLScript>>>('/scripts', { params });
  },

  get: (id: number) => {
    return api.get<any, BaseResponse<SQLScript>>(`/scripts/${id}`);
  },

  create: (data: CreateScriptRequest) => {
    return api.post<any, BaseResponse<SQLScript>>('/scripts', data);
  },

  update: (id: number, data: UpdateScriptRequest) => {
    return api.put<any, BaseResponse<SQLScript>>(`/scripts/${id}`, data);
  },

  delete: (id: number) => {
    return api.delete<any, BaseResponse<void>>(`/scripts/${id}`);
  },

  test: (data: TestScriptRequest) => {
    return api.post<any, BaseResponse<{ columns: string[]; rows: any[]; row_count: number }>>('/scripts/test', data);
  },

  // Script version review methods
  submitVersion: (scriptId: number, versionId: number) => {
    return api.post<any, BaseResponse<ScriptVersion>>(`/scripts/${scriptId}/versions/${versionId}/submit`);
  },

  approveVersion: (scriptId: number, versionId: number, comment?: string) => {
    return api.post<any, BaseResponse<ScriptVersion>>(`/scripts/${scriptId}/versions/${versionId}/approve`, { comment });
  },

  rejectVersion: (scriptId: number, versionId: number, comment: string) => {
    return api.post<any, BaseResponse<ScriptVersion>>(`/scripts/${scriptId}/versions/${versionId}/reject`, { comment });
  },

  listPendingReview: () => {
    return api.get<any, BaseResponse<PaginatedResponse<ScriptVersion>>>('/scripts/pending-review');
  },
};
