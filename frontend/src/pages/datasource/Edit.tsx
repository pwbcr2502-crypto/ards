import React, { useState, useEffect } from 'react';
import { Form, Input, InputNumber, Select, Button, Card, Space, message, Spin, Row, Col, Divider, Typography } from 'antd';
import { useNavigate, useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { datasourceApi } from '../../api/datasource';
// UpdateDataSourceRequest removed - using 'any' for form values transformation

const { TextArea } = Input;
const { Title, Text } = Typography;

const EditDataSource: React.FC = () => {
  const navigate = useNavigate();
  const { t } = useTranslation(['datasource', 'common']);
  const { id } = useParams<{ id: string }>();
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [fetching, setFetching] = useState(true);
  const [testing, setTesting] = useState(false);

  useEffect(() => {
    if (id) {
      loadData();
    }
  }, [id]);

  const loadData = async () => {
    setFetching(true);
    try {
      const response = await datasourceApi.get(Number(id)) as any;
      // Transform is_active to status for form
      const formData = {
        ...response,
        status: response.is_active ? 'active' : 'inactive'
      };
      form.setFieldsValue(formData);

      // If datasource has password, show masked value
      if (response.has_password) {
        form.setFieldValue('password', '••••••••');
      }
    } catch (error) {
      console.error('Failed to load datasource:', error);
      message.error(t('edit.loadFailed'));
    } finally {
      setFetching(false);
    }
  };

  const handleSubmit = async (values: any) => {
    setLoading(true);
    try {
      // Transform status to is_active for backend
      const submitData = {
        ...values,
        is_active: values.status === 'active'
      };
      // Don't send password if it's still the masked placeholder
      if (values.password === '••••••••') {
        delete submitData.password;
      }
      delete submitData.status;

      await datasourceApi.update(Number(id), submitData);
      message.success(t('edit.updateSuccess'));
      navigate('/datasources');
    } catch (error) {
      console.error('Failed to update datasource:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleTestConnection = async () => {
    try {
      const values = await form.validateFields(['type', 'host', 'port', 'database', 'username', 'password']);
      setTesting(true);

      let response: any;
      // In edit mode, always use testById to update connection_status in database
      if (id) {
        // Pass password only if user entered a new one (not masked)
        const password = values.password !== '••••••••' ? values.password : undefined;
        response = await datasourceApi.testById(Number(id), password);
      } else {
        // Create mode: test without saving to database
        response = await datasourceApi.testConnection(values);
      }

      if (response.success) {
        message.success(t('create.testConnectionSuccess'));
      } else {
        message.error(response.message || t('create.testConnectionFailed'));
      }
    } catch (error: any) {
      if (error.errorFields) {
        message.error(t('create.fillComplete'));
      } else {
        message.error(t('create.testConnectionFailed'));
      }
    } finally {
      setTesting(false);
    }
  };

  if (fetching) {
    return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  }

  return (
    <div style={{ padding: 24 }}>
      {/* Page Header */}
      <div style={{ marginBottom: 24 }}>
        <Title level={4} style={{ marginBottom: 8, marginTop: 0 }}>{t('edit.title')}</Title>
        <Text type="secondary">{t('edit.description')}</Text>
      </div>

      <Card>
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
        >
          {/* 基本信息 */}
          <Divider orientation="left">{t('create.sections.basic')}</Divider>
          <Row gutter={24}>
            <Col span={12}>
              <Form.Item
                name="name"
                label={t('create.fields.name')}
                rules={[{ required: true, message: t('create.fields.nameRequired') }]}
              >
                <Input placeholder={t('create.fields.namePlaceholder')} />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="status"
                label={t('create.fields.status')}
                rules={[{ required: true }]}
              >
                <Select
                  options={[
                    { label: t('create.fields.statusActive'), value: 'active' },
                    { label: t('create.fields.statusInactive'), value: 'inactive' },
                  ]}
                />
              </Form.Item>
            </Col>
          </Row>
          <Row>
            <Col span={24}>
              <Form.Item name="description" label={t('create.fields.description')}>
                <TextArea rows={3} placeholder={t('create.fields.descriptionPlaceholder')} />
              </Form.Item>
            </Col>
          </Row>

          {/* 连接信息 */}
          <Divider orientation="left">{t('create.sections.connection')}</Divider>
          <Row gutter={24}>
            <Col span={16}>
              <Form.Item
                name="host"
                label={t('create.fields.host')}
                rules={[{ required: true, message: t('create.fields.hostRequired') }]}
              >
                <Input placeholder={t('create.fields.hostPlaceholder')} />
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item
                name="port"
                label={t('create.fields.port')}
                rules={[{ required: true, message: t('create.fields.portRequired') }]}
              >
                <InputNumber min={1} max={65535} style={{ width: '100%' }} />
              </Form.Item>
            </Col>
          </Row>
          <Row gutter={24}>
            <Col span={24}>
              <Form.Item
                name="database"
                label={t('create.fields.database')}
                rules={[{ required: true, message: t('create.fields.databaseRequired') }]}
              >
                <Input placeholder={t('create.fields.databasePlaceholder')} />
              </Form.Item>
            </Col>
          </Row>
          <Row gutter={24}>
            <Col span={12}>
              <Form.Item
                name="username"
                label={t('create.fields.username')}
                rules={[{ required: true, message: t('create.fields.usernameRequired') }]}
              >
                <Input placeholder={t('create.fields.usernamePlaceholder')} />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="password"
                label={t('create.fields.password')}
                tooltip={t('edit.passwordTooltip')}
              >
                <Input.Password placeholder={t('edit.passwordPlaceholder')} />
              </Form.Item>
            </Col>
          </Row>

          {/* 底部按钮 */}
          <Divider />
          <Form.Item style={{ marginBottom: 0, textAlign: 'right' }}>
            <Space>
              <Button onClick={() => navigate('/datasources')}>{t('create.buttons.cancel')}</Button>
              <Button onClick={handleTestConnection} loading={testing}>
                {t('create.buttons.testConnection')}
              </Button>
              <Button type="primary" htmlType="submit" loading={loading}>
                {t('create.buttons.save')}
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
};

export default EditDataSource;
