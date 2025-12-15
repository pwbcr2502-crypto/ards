import React, { useEffect, useState } from 'react';
import { Card, Button, Space, message, Select, Descriptions, Tag, Empty, Spin } from 'antd';
import { EditOutlined, PlusOutlined, SettingOutlined, CheckCircleOutlined } from '@ant-design/icons';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import PageHeader from '../../components/common/PageHeader';
import { getDefaultSender, setDefaultSender, DefaultSenderResponse } from '../../api/settings';
import { mailSenderApi } from '../../api/mailSender';
import { MailSender } from '../../types/mailSender';

const SmtpSettings: React.FC = () => {
  const { t } = useTranslation('settings');
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [defaultSender, setDefaultSenderState] = useState<DefaultSenderResponse | null>(null);
  const [senders, setSenders] = useState<MailSender[]>([]);
  const [selectedSenderId, setSelectedSenderId] = useState<number | undefined>(undefined);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [senderRes, sendersRes] = await Promise.all([
        getDefaultSender(),
        mailSenderApi.list({ page: 1, page_size: 100, status: 'active' })
      ]);

      setDefaultSenderState(senderRes);
      setSenders(sendersRes.data?.items || []);
    } catch (error) {
      message.error(t('smtp.loadFailed'));
    } finally {
      setLoading(false);
    }
  };

  const handleSetDefault = async () => {
    if (!selectedSenderId) return;

    setSaving(true);
    try {
      const result = await setDefaultSender(selectedSenderId);
      setDefaultSenderState(result);
      setSelectedSenderId(undefined);
      message.success(t('smtp.setSuccess'));
    } catch (error) {
      message.error(t('smtp.setFailed'));
    } finally {
      setSaving(false);
    }
  };

  const renderDefaultSenderCard = () => {
    if (loading) {
      return (
        <Card>
          <div style={{ textAlign: 'center', padding: '40px 0' }}>
            <Spin />
          </div>
        </Card>
      );
    }

    if (!defaultSender) {
      return (
        <Card title={t('smtp.currentDefault')}>
          <Empty
            description={
              <Space direction="vertical" size="small">
                <span>{t('smtp.noDefaultSender')}</span>
                <span style={{ color: '#999', fontSize: '12px' }}>{t('smtp.noDefaultSenderHint')}</span>
              </Space>
            }
          >
            <Button
              type="primary"
              icon={<PlusOutlined />}
              onClick={() => navigate('/mail-senders/create')}
            >
              {t('smtp.createSender')}
            </Button>
          </Empty>
        </Card>
      );
    }

    return (
      <Card
        title={t('smtp.currentDefault')}
        extra={
          <Button
            type="link"
            icon={<EditOutlined />}
            onClick={() => navigate(`/mail-senders/edit/${defaultSender.id}`)}
          >
            {t('smtp.editSender')}
          </Button>
        }
      >
        <Descriptions column={2} size="small">
          <Descriptions.Item label={t('smtp.fields.name')}>
            {defaultSender.name}
          </Descriptions.Item>
          <Descriptions.Item label={t('smtp.fields.email')}>
            {defaultSender.email}
          </Descriptions.Item>
          <Descriptions.Item label={t('smtp.fields.smtpHost')}>
            {defaultSender.smtp_host || '-'}
          </Descriptions.Item>
          <Descriptions.Item label={t('smtp.fields.smtpPort')}>
            {defaultSender.smtp_port || '-'}
          </Descriptions.Item>
          <Descriptions.Item label={t('smtp.fields.status')}>
            <Tag color={defaultSender.is_active ? 'success' : 'default'} icon={<CheckCircleOutlined />}>
              {defaultSender.is_active ? t('smtp.status.active') : t('smtp.status.inactive')}
            </Tag>
          </Descriptions.Item>
        </Descriptions>
      </Card>
    );
  };

  const availableSenders = senders.filter(s => !defaultSender || s.id !== defaultSender.id);

  return (
    <div className="page-container">
      <PageHeader
        title={t('smtp.title')}
        description={t('smtp.description')}
      />

      <Space direction="vertical" size="large" style={{ width: '100%', maxWidth: 800 }}>
        {renderDefaultSenderCard()}

        {availableSenders.length > 0 && (
          <Card title={t('smtp.selectSender')}>
            <Space direction="vertical" size="middle" style={{ width: '100%' }}>
              <Space.Compact style={{ width: '100%' }}>
                <Select
                  style={{ flex: 1 }}
                  placeholder={t('smtp.selectPlaceholder')}
                  value={selectedSenderId}
                  onChange={setSelectedSenderId}
                  options={availableSenders.map(sender => ({
                    value: sender.id,
                    label: `${sender.name} (${sender.email})`,
                  }))}
                  allowClear
                />
                <Button
                  type="primary"
                  onClick={handleSetDefault}
                  loading={saving}
                  disabled={!selectedSenderId}
                >
                  {t('smtp.setAsDefault')}
                </Button>
              </Space.Compact>
            </Space>
          </Card>
        )}

        <Card>
          <Space>
            <Button
              icon={<SettingOutlined />}
              onClick={() => navigate('/mail-senders')}
            >
              {t('smtp.goToSenders')}
            </Button>
            <Button
              icon={<PlusOutlined />}
              onClick={() => navigate('/mail-senders/create')}
            >
              {t('smtp.createSender')}
            </Button>
          </Space>
        </Card>
      </Space>
    </div>
  );
};

export default SmtpSettings;
