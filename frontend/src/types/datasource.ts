export type DatabaseType = 'mysql' | 'postgresql' | 'oracle' | 'sqlserver' | 'sqlite';

export interface DataSource {
  id: number;
  name: string;
  type: DatabaseType;
  host: string;
  port: number;
  database: string;
  username: string;
  description?: string;
  status?: 'active' | 'inactive';
  is_active?: boolean;
  created_at: string;
  updated_at: string;
  created_by?: number;
  has_password?: boolean;
  connection_status?: 'available' | 'unavailable' | null;
  last_tested_at?: string;
}

export interface CreateDataSourceRequest {
  name: string;
  type: DatabaseType;
  host: string;
  port: number;
  database: string;
  username: string;
  password: string;
  description?: string;
}

export interface UpdateDataSourceRequest {
  name?: string;
  host?: string;
  port?: number;
  database?: string;
  username?: string;
  password?: string;
  description?: string;
  status?: 'active' | 'inactive';
}

export interface TestConnectionRequest {
  type: DatabaseType;
  host: string;
  port: number;
  database: string;
  username: string;
  password: string;
}
