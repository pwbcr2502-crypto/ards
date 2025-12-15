export interface BaseResponse<T = any> {
  code: number;
  message: string;
  data: T;
}

export interface PaginationParams {
  page?: number;
  page_size?: number;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export type Status = 'active' | 'inactive' | 'disabled' | 'draft' | 'pending' | 'running' | 'success' | 'failed' | 'cancelled' | 'paused' | 'pending_approval' | 'rejected' | 'pending_delete';

export interface UserRole {
  id: number;
  name: 'operator' | 'reviewer' | 'admin' | 'executor';
}

export type RoleType = 'operator' | 'reviewer' | 'admin' | 'executor';

export interface User {
  id: number;
  username: string;
  email: string;
  is_active: boolean;
  is_superuser: boolean;
  roles: UserRole[];
  created_at: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: User;
}
