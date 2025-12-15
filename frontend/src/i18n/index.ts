import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import LanguageDetector from 'i18next-browser-languagedetector';

import enCommon from './locales/en/common.json';
import zhCommon from './locales/zh/common.json';
import enAuth from './locales/en/auth.json';
import zhAuth from './locales/zh/auth.json';
import enDashboard from './locales/en/dashboard.json';
import zhDashboard from './locales/zh/dashboard.json';
import enDatasource from './locales/en/datasource.json';
import zhDatasource from './locales/zh/datasource.json';
import enScript from './locales/en/script.json';
import zhScript from './locales/zh/script.json';
import enTask from './locales/en/task.json';
import zhTask from './locales/zh/task.json';
import enExecution from './locales/en/execution.json';
import zhExecution from './locales/zh/execution.json';
import enRecipient from './locales/en/recipient.json';
import zhRecipient from './locales/zh/recipient.json';
import enSettings from './locales/en/settings.json';
import zhSettings from './locales/zh/settings.json';
import enMailTemplate from './locales/en/mailTemplate.json';
import zhMailTemplate from './locales/zh/mailTemplate.json';
import enMailSender from './locales/en/mailSender.json';
import zhMailSender from './locales/zh/mailSender.json';
import enUser from './locales/en/user.json';
import zhUser from './locales/zh/user.json';
import enReview from './locales/en/review.json';
import zhReview from './locales/zh/review.json';

const resources = {
  en: {
    common: enCommon,
    auth: enAuth,
    dashboard: enDashboard,
    datasource: enDatasource,
    script: enScript,
    task: enTask,
    execution: enExecution,
    recipient: enRecipient,
    settings: enSettings,
    mailTemplate: enMailTemplate,
    mailSender: enMailSender,
    user: enUser,
    review: enReview,
  },
  zh: {
    common: zhCommon,
    auth: zhAuth,
    dashboard: zhDashboard,
    datasource: zhDatasource,
    script: zhScript,
    task: zhTask,
    execution: zhExecution,
    recipient: zhRecipient,
    settings: zhSettings,
    mailTemplate: zhMailTemplate,
    mailSender: zhMailSender,
    user: zhUser,
    review: zhReview,
  },
};

i18n
  .use(LanguageDetector)
  .use(initReactI18next)
  .init({
    resources,
    fallbackLng: 'en',
    defaultNS: 'common',
    ns: ['common', 'auth', 'dashboard', 'datasource', 'script', 'task', 'execution', 'recipient', 'settings', 'mailTemplate', 'mailSender', 'user', 'review'],
    detection: {
      order: ['localStorage', 'navigator'],
      lookupLocalStorage: 'i18nextLng',
      caches: ['localStorage'],
    },
    interpolation: { escapeValue: false },
  });

export default i18n;
