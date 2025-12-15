import React, { useState } from 'react';
import { Form, Input, InputNumber, Button, Card, message, Switch, Row, Col } from 'antd';
import { useTranslation } from 'react-i18next';
import PageHeader from '../../components/common/PageHeader';

const SystemSettings: React.FC = () => {
  const { t } = useTranslation(['settings', 'common']);
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (values: any) => {
    setLoading(true);
    try {
      // TODO: Call API to save system settings
      console.log('System settings:', values);
      message.success(t('system.saveSuccess'));
    } catch (error) {
      console.error('Failed to save system settings:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-container">
      <PageHeader
        title={t('system.title')}
        description={t('system.description')}
      />

      <Card style={{ maxWidth: 800, margin: '0 auto' }}>
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          initialValues={{
            max_concurrent_tasks: 5,
            task_timeout_seconds: 3600,
            enable_email_notifications: true,
            retention_days: 90,
          }}
        >
          <Form.Item
            name="system_name"
            label={t('system.fields.systemName')}
          >
            <Input placeholder={t('system.fields.systemNamePlaceholder')} />
          </Form.Item>

          <Row gutter={24}>
            <Col span={12}>
              <Form.Item
                name="max_concurrent_tasks"
                label={t('system.fields.maxConcurrent')}
                rules={[{ required: true, message: t('system.fields.maxConcurrentRequired') }]}
              >
                <InputNumber min={1} max={100} style={{ width: '100%' }} />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="task_timeout_seconds"
                label={t('system.fields.timeout')}
                rules={[{ required: true, message: t('system.fields.timeoutRequired') }]}
              >
                <InputNumber min={60} max={86400} style={{ width: '100%' }} />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={24}>
            <Col span={12}>
              <Form.Item
                name="retention_days"
                label={t('system.fields.retention')}
                rules={[{ required: true, message: t('system.fields.retentionRequired') }]}
              >
                <InputNumber min={1} max={365} style={{ width: '100%' }} />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="log_level"
                label={t('system.fields.logLevel')}
              >
                <Input placeholder={t('system.fields.logLevelPlaceholder')} />
              </Form.Item>
            </Col>
          </Row>

          <Form.Item
            name="enable_email_notifications"
            label={t('system.fields.emailNotifications')}
            valuePropName="checked"
          >
            <Switch />
          </Form.Item>

          <Form.Item style={{ marginTop: 16 }}>
            <Button type="primary" htmlType="submit" loading={loading}>
              {t('system.buttons.save')}
            </Button>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
};

export default SystemSettings;
