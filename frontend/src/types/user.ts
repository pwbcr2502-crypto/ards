export interface Role {
  id: number;
  name: 'admin' | 'reviewer' | 'operator' | 'executor';
  description: string;
  created_at: string;
  updated_at: string;
  user_count: number;
  menu_keys: string[];
}

export interface UserDetail {
  id: number;
  username: string;
  email: string | null;
  full_name: string | null;
  is_active: boolean;
  is_superuser: boolean;
  roles: Role[];
  created_at: string;
  updated_at: string;
}

export interface CreateUserRequest {
  username: string;
  email?: string;
  password: string;
  full_name?: string;
  is_active?: boolean;
  role_ids: number[];
}

export interface UpdateUserRequest {
  email?: string;
  full_name?: string;
  is_active?: boolean;
  role_ids?: number[];
}

export interface ResetPasswordRequest {
  new_password: string;
}

export interface UpdateRoleMenusRequest {
  menu_keys: string[];
}

export interface MenuItem {
  key: string;
  label: string;
  icon?: string;
  children?: MenuItem[];
}
