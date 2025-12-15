import React from 'react';
import { Dropdown } from 'antd';
import { GlobalOutlined } from '@ant-design/icons';
import { useTranslation } from 'react-i18next';
import type { MenuProps } from 'antd';

const LanguageSwitcher: React.FC = () => {
  const { i18n, t } = useTranslation('common');

  const handleLanguageChange = (lang: string) => {
    i18n.changeLanguage(lang);
  };

  const menuItems: MenuProps['items'] = [
    {
      key: 'zh',
      label: t('languages.zh'),
      onClick: () => handleLanguageChange('zh'),
    },
    {
      key: 'en',
      label: t('languages.en'),
      onClick: () => handleLanguageChange('en'),
    },
  ];

  const getCurrentLanguageLabel = () => {
    const current = i18n.language?.startsWith('zh') ? 'zh' : 'en';
    return t(`languages.${current}`);
  };

  return (
    <Dropdown menu={{ items: menuItems }} placement="bottomRight">
      <div style={{ cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '8px' }}>
        <GlobalOutlined style={{ fontSize: '16px' }} />
        <span>{getCurrentLanguageLabel()}</span>
      </div>
    </Dropdown>
  );
};

export default LanguageSwitcher;
