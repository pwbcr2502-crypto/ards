import axios, { AxiosError } from 'axios';
import { message } from 'antd';
import i18n from '../i18n';

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Ensure URL has trailing slash for POST/PUT/DELETE to avoid 307 redirect body loss
    if (config.url && ['post', 'put', 'delete'].includes(config.method?.toLowerCase() || '')) {
      if (!config.url.endsWith('/')) {
        config.url = config.url + '/';
      }
    }

    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    // Add Accept-Language header for i18n
    const language = localStorage.getItem('i18nextLng') || 'en';
    config.headers['Accept-Language'] = language;

    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response.data;
  },
  (error: AxiosError<any>) => {
    if (error.response) {
      const { status, data } = error.response;

      if (status === 401) {
        // Don't redirect on auth endpoints - let login form handle its own error
        const isAuthEndpoint = error.config?.url?.includes('/auth/');
        if (!isAuthEndpoint) {
          localStorage.removeItem('access_token');
          localStorage.removeItem('user');
          window.location.href = '/login';
          message.error(i18n.t('common:message.loginExpired'));
        }
      } else if (status === 403) {
        message.error(i18n.t('common:message.noPermission'));
      } else if (status === 404) {
        message.error(i18n.t('common:message.notFound'));
      } else if (status === 500) {
        message.error(data?.message || i18n.t('common:message.serverError'));
      } else {
        message.error(data?.message || i18n.t('common:message.requestFailed'));
      }
    } else if (error.request) {
      message.error(i18n.t('common:message.networkError'));
    } else {
      message.error(i18n.t('common:message.configError'));
    }

    return Promise.reject(error);
  }
);

export default api;
