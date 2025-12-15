import api from './index';
import { BaseResponse, PaginatedResponse, PaginationParams } from '../types/common';
import { ReportTask, CreateTaskRequest, UpdateTaskRequest, TaskStats, TaskStatus, TaskEmailConfigPayload } from '../types/task';

export const taskApi = {
  // Get task statistics
  stats: () => {
    return api.get<any, BaseResponse<TaskStats>>('/tasks/stats');
  },

  list: (params?: PaginationParams & { status?: TaskStatus; search?: string }) => {
    return api.get<any, BaseResponse<PaginatedResponse<ReportTask>>>('/tasks', { params });
  },

  get: (id: number) => {
    return api.get<any, BaseResponse<ReportTask>>(`/tasks/${id}`);
  },

  create: (data: CreateTaskRequest) => {
    return api.post<any, BaseResponse<ReportTask>>('/tasks', data);
  },

  update: (id: number, data: UpdateTaskRequest) => {
    return api.put<any, BaseResponse<ReportTask>>(`/tasks/${id}`, data);
  },

  delete: (id: number) => {
    return api.delete<any, BaseResponse<void>>(`/tasks/${id}`);
  },

  run: (id: number) => {
    return api.post<any, BaseResponse<{ execution_id: number }>>(`/tasks/${id}/execute`);
  },

  // Status transition methods
  submit: (id: number) => {
    return api.post<any, BaseResponse<ReportTask>>(`/tasks/${id}/submit`);
  },

  approve: (id: number, comment?: string) => {
    return api.post<any, BaseResponse<ReportTask>>(`/tasks/${id}/approve`, { comment });
  },

  reject: (id: number, comment: string) => {
    return api.post<any, BaseResponse<ReportTask>>(`/tasks/${id}/reject`, { comment });
  },

  activate: (id: number) => {
    return api.post<any, BaseResponse<ReportTask>>(`/tasks/${id}/activate`);
  },

  deactivate: (id: number) => {
    return api.post<any, BaseResponse<ReportTask>>(`/tasks/${id}/deactivate`);
  },

  upsertEmailConfig: (taskId: number, data: TaskEmailConfigPayload) => {
    return api.put<any, BaseResponse<any>>(`/tasks/${taskId}/email-config`, data);
  },

  // Request task deletion (Operator)
  requestDelete: (id: number) => {
    return api.post<any, BaseResponse<ReportTask>>(`/tasks/${id}/request-delete`);
  },

  // Approve task deletion (Reviewer/Admin)
  approveDelete: (id: number, comment?: string) => {
    return api.post<any, BaseResponse<void>>(`/tasks/${id}/approve-delete`, { comment });
  },
};
