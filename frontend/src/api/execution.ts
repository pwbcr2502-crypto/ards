import api from './index';
import { BaseResponse, PaginatedResponse, PaginationParams } from '../types/common';
import { TaskExecution } from '../types/task';

export interface ExecutionListParams extends PaginationParams {
  status?: string;
  task_id?: number;
  task_name?: string;
  report_period?: string;
  target_department?: string;
}

export const executionApi = {
  list: (params?: ExecutionListParams) => {
    return api.get<any, BaseResponse<PaginatedResponse<TaskExecution>>>('/executions', { params });
  },

  getStats: async () => {
    const [dsRes, scriptRes, taskRes, execRes] = await Promise.all([
      api.get('/datasources/', { params: { page: 1, page_size: 1 } }),
      api.get('/scripts/', { params: { page: 1, page_size: 1 } }),
      api.get('/tasks/', { params: { page: 1, page_size: 1 } }),
      api.get('/executions/', { params: { page: 1, page_size: 100, status: 'success' } }),
    ]) as any[];
    return {
      datasources: dsRes.total || 0,
      scripts: scriptRes.total || 0,
      tasks: taskRes.total || 0,
      successful_executions: execRes.total || 0,
    };
  },

  get: (id: number) => {
    return api.get<any, BaseResponse<TaskExecution>>(`/executions/${id}`);
  },

  cancel: (id: number) => {
    return api.post<any, BaseResponse<TaskExecution>>(`/executions/${id}/cancel`);
  },

  download: (id: number) => {
    return api.get(`/executions/${id}/download`, {
      responseType: 'blob',
    });
  },

  retry: (id: number) => {
    return api.post<any, BaseResponse<{ execution_id: number }>>(`/executions/${id}/retry`);
  },
};
