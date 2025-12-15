import React, { useState, useEffect } from 'react';
import { Form, Input, Select, Button, Card, Space, message, Table, Modal, Spin, Row, Col, Typography } from 'antd';
import { PlusOutlined, DeleteOutlined, PlayCircleOutlined } from '@ant-design/icons';
import { useNavigate, useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import SqlEditor from '../../components/common/SqlEditor';
import { scriptApi } from '../../api/script';
import { datasourceApi } from '../../api/datasource';
import { UpdateScriptRequest, ScriptParameter } from '../../types/script';
import { DataSource } from '../../types/datasource';
import TestExecutionModal from '../../components/script/TestExecutionModal';

const { TextArea } = Input;
const { Title, Text } = Typography;

const EditScript: React.FC = () => {
  const navigate = useNavigate();
  const { t } = useTranslation(['script', 'common']);
  const { id } = useParams<{ id: string }>();
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [fetching, setFetching] = useState(true);
  const [datasources, setDatasources] = useState<DataSource[]>([]);
  const [parameters, setParameters] = useState<ScriptParameter[]>([]);
  const [sqlContent, setSqlContent] = useState('');
  const [paramModalVisible, setParamModalVisible] = useState(false);
  const [testModalVisible, setTestModalVisible] = useState(false);
  const [paramForm] = Form.useForm();

  useEffect(() => {
    if (id) {
      loadAllData();
    }
  }, [id]);

  // Load datasources - returns data for parallel loading
  const loadDatasources = async (): Promise<DataSource[]> => {
    try {
      const response = await datasourceApi.list({ page: 1, page_size: 100, status: 'active' }) as any;
      return response.items || [];
    } catch (error) {
      console.error('Failed to load datasources:', error);
      return [];
    }
  };

  const loadAllData = async () => {
    setFetching(true);
    try {
      // Load datasources and script data in parallel for better performance
      const [datasourcesResult, script] = await Promise.all([
        loadDatasources(),
        scriptApi.get(Number(id)) as Promise<any>
      ]);

      // Set datasources from parallel load
      if (datasourcesResult) {
        setDatasources(datasourcesResult);
      }

      // Process script data
      // Convert is_active to status for form display
      let status = 'draft';
      if (script.status) {
        status = script.status;
      } else if (script.is_active !== undefined) {
        status = script.is_active ? 'active' : 'disabled';
      }
      form.setFieldsValue({
        name: script.name,
        datasource_id: script.datasource_id,
        report_period: script.report_period,
        target_department: script.target_department,
        description: script.description,
        status: status,
      });
      // Get SQL from current version in versions array
      const currentVersion = script.versions?.find(
        (v: any) => v.version === script.current_version
      );
      setSqlContent(currentVersion?.sql_content || '');
      setParameters(script.parameters || []);
    } catch (error) {
      console.error('Failed to load script:', error);
      message.error(t('edit.loadFailed'));
    } finally {
      setFetching(false);
    }
  };

  const handleAddParameter = () => {
    paramForm.resetFields();
    setParamModalVisible(true);
  };

  const handleParamSubmit = async () => {
    try {
      const values = await paramForm.validateFields();
      setParameters([...parameters, values]);
      setParamModalVisible(false);
      message.success(t('create.paramModal.paramAddSuccess'));
    } catch (error) {
      console.error('Validation failed:', error);
    }
  };

  const handleDeleteParameter = (index: number) => {
    setParameters(parameters.filter((_, i) => i !== index));
  };

  const handleSubmit = async (values: any) => {
    if (!sqlContent.trim()) {
      message.error(t('edit.sqlRequired'));
      return;
    }

    setLoading(true);
    try {
      const data: UpdateScriptRequest = {
        ...values,
        sql_content: sqlContent,
        parameters: parameters.length > 0 ? parameters : undefined,
      };
      await scriptApi.update(Number(id), data);
      message.success(t('edit.updateSuccess'));
      navigate('/scripts');
    } catch (error) {
      console.error('Failed to update script:', error);
    } finally {
      setLoading(false);
    }
  };

  const paramColumns = [
    { title: t('create.paramTable.name'), dataIndex: 'name', key: 'name' },
    { title: t('create.paramTable.type'), dataIndex: 'type', key: 'type' },
    { title: t('create.paramTable.required'), dataIndex: 'required', key: 'required', render: (v: boolean) => v ? t('create.paramTable.requiredYes') : t('create.paramTable.requiredNo') },
    { title: t('create.paramTable.defaultValue'), dataIndex: 'default_value', key: 'default_value' },
    {
      title: t('create.paramTable.actions'),
      key: 'action',
      render: (_: any, __: any, index: number) => (
        <Button
          type="link"
          danger
          icon={<DeleteOutlined />}
          onClick={() => handleDeleteParameter(index)}
        >
          {t('create.paramTable.delete')}
        </Button>
      ),
    },
  ];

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

      <Form
        form={form}
        layout="vertical"
        onFinish={handleSubmit}
      >
        {/* Card 1: 基本信息 */}
        <Card title={t('create.sections.basic')} style={{ marginBottom: 16 }}>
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
                name="datasource_id"
                label={t('create.fields.datasource')}
                rules={[{ required: true, message: t('create.fields.datasourceRequired') }]}
              >
                <Select
                  placeholder={t('create.fields.datasourcePlaceholder')}
                  options={datasources.map(ds => ({ label: ds.name, value: ds.id }))}
                />
              </Form.Item>
            </Col>
          </Row>
          <Row gutter={24}>
            <Col span={12}>
              <Form.Item name="report_period" label={t('create.fields.reportPeriod')}>
                <Select placeholder={t('create.fields.reportPeriodPlaceholder')} allowClear>
                  <Select.Option value="daily">{t('create.fields.reportPeriodDaily')}</Select.Option>
                  <Select.Option value="weekly">{t('create.fields.reportPeriodWeekly')}</Select.Option>
                  <Select.Option value="semi_monthly">{t('create.fields.reportPeriodSemiMonthly')}</Select.Option>
                  <Select.Option value="monthly">{t('create.fields.reportPeriodMonthly')}</Select.Option>
                  <Select.Option value="quarterly">{t('create.fields.reportPeriodQuarterly')}</Select.Option>
                  <Select.Option value="annual">{t('create.fields.reportPeriodAnnual')}</Select.Option>
                  <Select.Option value="other">{t('create.fields.reportPeriodOther')}</Select.Option>
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item name="target_department" label={t('create.fields.targetDepartment')}>
                <Select placeholder={t('create.fields.targetDepartmentPlaceholder')} allowClear>
                  <Select.Option value="business">{t('create.fields.targetDepartmentBusiness')}</Select.Option>
                  <Select.Option value="finance">{t('create.fields.targetDepartmentFinance')}</Select.Option>
                  <Select.Option value="compliance">{t('create.fields.targetDepartmentCompliance')}</Select.Option>
                  <Select.Option value="risk">{t('create.fields.targetDepartmentRisk')}</Select.Option>
                  <Select.Option value="internal_audit">{t('create.fields.targetDepartmentInternalAudit')}</Select.Option>
                  <Select.Option value="other">{t('create.fields.targetDepartmentOther')}</Select.Option>
                </Select>
              </Form.Item>
            </Col>
          </Row>
          <Row gutter={24}>
            <Col span={12}>
              <Form.Item
                name="status"
                label={t('create.fields.status')}
                rules={[{ required: true }]}
              >
                <Select
                  options={[
                    { label: t('create.fields.statusDraft'), value: 'draft' },
                    { label: t('create.fields.statusActive'), value: 'active' },
                    { label: t('create.fields.statusDisabled'), value: 'disabled' },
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
        </Card>

        <Card title={t('create.sections.sqlContent')} style={{ marginBottom: 16 }}>
          <Form.Item label="" required>
            <SqlEditor
              value={sqlContent}
              onChange={(value) => setSqlContent(value || '')}
            />
          </Form.Item>
        </Card>

        {/* Card 3: 参数配置 */}
        <Card
          title={t('create.sections.parameters')}
          extra={
            <Button icon={<PlusOutlined />} onClick={handleAddParameter}>
              {t('create.buttons.addParameter')}
            </Button>
          }
          style={{ marginBottom: 16 }}
        >
          <Table
            columns={paramColumns}
            dataSource={parameters}
            rowKey="name"
            pagination={false}
            size="small"
            locale={{ emptyText: t('create.paramTable.empty') }}
          />
        </Card>

        {/* 底部按钮 */}
        <div style={{ textAlign: 'right' }}>
          <Space>
            <Button onClick={() => navigate('/scripts')}>{t('create.buttons.cancel')}</Button>
            <Button
              icon={<PlayCircleOutlined />}
              onClick={() => setTestModalVisible(true)}
              disabled={!sqlContent.trim() || !form.getFieldValue('datasource_id')}
            >
              {t('create.buttons.test')}
            </Button>
            <Button type="primary" htmlType="submit" loading={loading}>
              {t('create.buttons.save')}
            </Button>
          </Space>
        </div>
      </Form>

      <Modal
        title={t('create.paramModal.title')}
        open={paramModalVisible}
        onOk={handleParamSubmit}
        onCancel={() => setParamModalVisible(false)}
      >
        <Form form={paramForm} layout="vertical">
          <Form.Item
            name="name"
            label={t('create.paramModal.paramName')}
            rules={[{ required: true, message: t('create.paramModal.paramNameRequired') }]}
          >
            <Input placeholder={t('create.paramModal.paramNamePlaceholder')} />
          </Form.Item>
          <Form.Item
            name="type"
            label={t('create.paramModal.paramType')}
            rules={[{ required: true, message: t('create.paramModal.paramTypeRequired') }]}
          >
            <Select
              options={[
                { label: t('create.paramModal.typeString'), value: 'string' },
                { label: t('create.paramModal.typeNumber'), value: 'number' },
                { label: t('create.paramModal.typeDate'), value: 'date' },
                { label: t('create.paramModal.typeDatetime'), value: 'datetime' },
                { label: t('create.paramModal.typeBoolean'), value: 'boolean' },
              ]}
            />
          </Form.Item>
          <Form.Item name="default_value" label={t('create.paramModal.paramDefault')}>
            <Input placeholder={t('create.paramModal.paramDefaultPlaceholder')} />
          </Form.Item>
          <Form.Item name="required" label={t('create.paramModal.paramRequired')}>
            <Select
              options={[
                { label: t('create.paramModal.requiredYes'), value: true },
                { label: t('create.paramModal.requiredNo'), value: false },
              ]}
            />
          </Form.Item>
          <Form.Item name="description" label={t('create.paramModal.paramDescription')}>
            <Input placeholder={t('create.paramModal.paramDescriptionPlaceholder')} />
          </Form.Item>
        </Form>
      </Modal>

      <TestExecutionModal
        visible={testModalVisible}
        onClose={() => setTestModalVisible(false)}
        sqlContent={sqlContent}
        datasourceId={form.getFieldValue('datasource_id')}
        customParameters={parameters}
      />
    </div>
  );
};

export default EditScript;
