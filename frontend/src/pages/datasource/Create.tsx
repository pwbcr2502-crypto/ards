import React, { useState } from 'react';
import { Form, Input, InputNumber, Select, Button, Card, Space, message, Row, Col, Divider, Typography } from 'antd';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { datasourceApi } from '../../api/datasource';
import { CreateDataSourceRequest, DatabaseType } from '../../types/datasource';

const { TextArea } = Input;
const { Title, Text } = Typography;

const CreateDataSource: React.FC = () => {
  const navigate = useNavigate();
  const { t } = useTranslation(['datasource', 'common']);
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [testing, setTesting] = useState(false);

  const databaseTypes = [
    { label: 'MySQL', value: 'mysql' },
    { label: 'PostgreSQL', value: 'postgresql' },
    { label: 'Oracle', value: 'oracle' },
    { label: 'SQL Server', value: 'sqlserver' },
    { label: 'SQLite', value: 'sqlite' },
  ];

  const defaultPorts: Record<DatabaseType, number> = {
    mysql: 3306,
    postgresql: 5432,
    oracle: 1521,
    sqlserver: 1433,
    sqlite: 0,
  };

  const handleTypeChange = (type: DatabaseType) => {
    form.setFieldValue('port', defaultPorts[type]);
  };

  const handleTestConnection = async () => {
    try {
      const values = await form.validateFields(['type', 'host', 'port', 'database', 'username', 'password']);
      setTesting(true);
      const response = await datasourceApi.testConnection(values);
      if (response.data.success) {
        message.success(t('create.testConnectionSuccess'));
      } else {
        message.error(response.data.message || t('create.testConnectionFailed'));
      }
    } catch (error: any) {
      if (error.errorFields) {
        message.error(t('create.fillComplete'));
      }
    } finally {
      setTesting(false);
    }
  };

  const handleSubmit = async (values: CreateDataSourceRequest) => {
    setLoading(true);
    try {
      await datasourceApi.create(values);
      message.success(t('create.createSuccess'));
      navigate('/datasources');
    } catch (error) {
      console.error('Failed to create datasource:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: 24 }}>
      {/* Page Header */}
      <div style={{ marginBottom: 24 }}>
        <Title level={4} style={{ marginBottom: 8, marginTop: 0 }}>{t('create.title')}</Title>
        <Text type="secondary">{t('create.description')}</Text>
      </div>

      <Card>
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          initialValues={{ port: 3306, type: 'mysql', status: 'active' }}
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
                name="type"
                label={t('create.fields.type')}
                rules={[{ required: true, message: t('create.fields.typeRequired') }]}
              >
                <Select options={databaseTypes} onChange={handleTypeChange} />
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
                rules={[{ required: true, message: t('create.fields.passwordRequired') }]}
              >
                <Input.Password placeholder={t('create.fields.passwordPlaceholder')} />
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

export default CreateDataSource;
