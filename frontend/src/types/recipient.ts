export interface Recipient {
  id: number;
  name: string;
  email: string;
  department?: string;
  phone?: string;
  status?: 'active' | 'inactive';
  is_active?: boolean;
  created_at: string;
  updated_at: string;
  created_by?: number;
}

export interface CreateRecipientRequest {
  name: string;
  email: string;
  department?: string;
  phone?: string;
}

export interface UpdateRecipientRequest {
  name?: string;
  email?: string;
  department?: string;
  phone?: string;
  status?: 'active' | 'inactive';
}

export interface RecipientGroup {
  id: number;
  name: string;
  description?: string;
  recipient_ids: number[];
  recipients?: Recipient[];
  default_usage: 'to' | 'cc' | 'both';
  status?: 'active' | 'inactive';
  is_active?: boolean;
  created_at: string;
  updated_at: string;
  created_by?: number;
}

export interface CreateRecipientGroupRequest {
  name: string;
  description?: string;
  recipient_ids: number[];
  default_usage?: 'to' | 'cc' | 'both';
  is_active?: boolean;
}

export interface UpdateRecipientGroupRequest {
  name?: string;
  description?: string;
  recipient_ids?: number[];
  default_usage?: 'to' | 'cc' | 'both';
  status?: 'active' | 'inactive';
  is_active?: boolean;
}
