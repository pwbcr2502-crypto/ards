import { create } from 'zustand';
import { User, RoleType } from '../types/common';

interface UserState {
  user: User | null;
  token: string | null;
  setUser: (user: User | null) => void;
  setToken: (token: string | null) => void;
  logout: () => void;
  initFromStorage: () => void;
  hasRole: (role: RoleType) => boolean;
  isOperator: () => boolean;
  isReviewer: () => boolean;
  isAdmin: () => boolean;
  isExecutor: () => boolean;
  canEdit: () => boolean;
  canReview: () => boolean;
  canExecute: () => boolean;
}

export const useUserStore = create<UserState>((set, get) => ({
  user: null,
  token: null,

  setUser: (user) => {
    set({ user });
    if (user) {
      localStorage.setItem('user', JSON.stringify(user));
    } else {
      localStorage.removeItem('user');
    }
  },

  setToken: (token) => {
    set({ token });
    if (token) {
      localStorage.setItem('access_token', token);
    } else {
      localStorage.removeItem('access_token');
    }
  },

  logout: () => {
    set({ user: null, token: null });
    localStorage.removeItem('user');
    localStorage.removeItem('access_token');
  },

  initFromStorage: () => {
    const token = localStorage.getItem('access_token');
    const userStr = localStorage.getItem('user');
    const user = userStr ? JSON.parse(userStr) : null;
    set({ token, user });
  },

  hasRole: (role) => {
    const user = get().user;
    return user?.roles?.some(r => r.name === role) ?? false;
  },

  isOperator: () => {
    return get().hasRole('operator') || get().hasRole('admin');
  },

  isReviewer: () => {
    return get().hasRole('reviewer') || get().hasRole('admin');
  },

  isAdmin: () => {
    return get().hasRole('admin');
  },

  isExecutor: () => {
    // Pure executor role (not operator/reviewer/admin)
    return get().hasRole('executor');
  },

  canEdit: () => {
    // Executor cannot edit - only operator and admin can
    return get().hasRole('operator') || get().hasRole('admin');
  },

  canReview: () => {
    return get().isReviewer() || get().isAdmin();
  },

  canExecute: () => {
    // Can execute tasks: executor, operator, reviewer, or admin
    return get().hasRole('executor') ||
           get().hasRole('operator') ||
           get().hasRole('reviewer') ||
           get().hasRole('admin');
  },
}));
