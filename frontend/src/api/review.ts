import api from './index';
import { BaseResponse, PaginatedResponse, PaginationParams } from '../types/common';
import { ScriptVersion } from '../types/script';
import { ReportTask } from '../types/task';
import { ReviewLog } from '../types/review';

export const reviewApi = {
  listPendingScripts: (params?: PaginationParams) => {
    return api.get<any, BaseResponse<PaginatedResponse<ScriptVersion>>>('/review/scripts', { params });
  },

  listPendingTasks: (params?: PaginationParams) => {
    return api.get<any, BaseResponse<PaginatedResponse<ReportTask>>>('/review/tasks', { params });
  },

  listActors: () => {
    return api.get<any, BaseResponse<{ items: Array<{ id: number; username: string }> }>>('/review/actors');
  },

  listLogs: (params?: PaginationParams & {
    resource_type?: string;
    action?: string;
    actor_id?: number;
    start_date?: string;
    end_date?: string;
  }) => {
    return api.get<any, BaseResponse<PaginatedResponse<ReviewLog>>>('/review/logs', { params });
  },
};
