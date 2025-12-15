import React, { useMemo } from 'react';
import { ConfigProvider } from 'antd';
import { useTranslation } from 'react-i18next';
import zhCN from 'antd/locale/zh_CN';
import enUS from 'antd/locale/en_US';
import dayjs from 'dayjs';
import 'dayjs/locale/zh-cn';
import 'dayjs/locale/en';

interface AntdLocaleProviderProps {
  children: React.ReactNode;
}

const AntdLocaleProvider: React.FC<AntdLocaleProviderProps> = ({ children }) => {
  const { i18n } = useTranslation();

  const locale = useMemo(() => {
    const currentLang = i18n.language;

    // Set dayjs locale
    if (currentLang === 'zh') {
      dayjs.locale('zh-cn');
      return zhCN;
    } else {
      dayjs.locale('en');
      return enUS;
    }
  }, [i18n.language]);

  return (
    <ConfigProvider
      locale={locale}
      theme={{
        token: {
          colorPrimary: '#1890ff',
          borderRadius: 4,
        },
      }}
    >
      {children}
    </ConfigProvider>
  );
};

export default AntdLocaleProvider;
