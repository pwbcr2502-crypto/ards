import React, { useState, useMemo } from 'react';
import { Modal, Tabs, Form, Input, InputNumber, DatePicker, Switch, Button, Alert, Table, Space, Typography } from 'antd';
import { PlayCircleOutlined } from '@ant-design/icons';
import { useTranslation } from 'react-i18next';
import dayjs from 'dayjs';
import { scriptApi } from '../../api/script';
import { ScriptParameter } from '../../types/script';

const { Text } = Typography;

interface TestExecutionModalProps {
  visible: boolean;
  onClose: () => void;
  sqlContent: string;
  datasourceId: number | undefined;
  customParameters: ScriptParameter[];
}

interface TestResult {
  columns: string[];
  rows: any[];
  row_count: number;
}

const TestExecutionModal: React.FC<TestExecutionModalProps> = ({
  visible,
  onClose,
  sqlContent,
  datasourceId,
  customParameters,
}) => {
  const { t } = useTranslation(['script', 'common']);
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [testResult, setTestResult] = useState<TestResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<string>('params');
  const [executionTime, setExecutionTime] = useState<number>(0);

  // 系统参数列表及其默认值
  const systemParameters = useMemo(() => {
    const now = dayjs();
    return {
      today: now.format('YYYY-MM-DD'),
      yesterday: now.subtract(1, 'day').format('YYYY-MM-DD'),
      month_begin: now.startOf('month').format('YYYY-MM-DD'),
      month_end: now.endOf('month').format('YYYY-MM-DD'),
      last_month_begin: now.subtract(1, 'month').startOf('month').format('YYYY-MM-DD'),
      last_month_end: now.subtract(1, 'month').endOf('month').format('YYYY-MM-DD'),
      week_begin: now.startOf('week').format('YYYY-MM-DD'),
      quarter_begin: now.month(Math.floor(now.month() / 3) * 3).startOf('month').format('YYYY-MM-DD'),
      year_begin: now.startOf('year').format('YYYY-MM-DD'),
      yyyyMMdd: now.format('YYYYMMDD'),
    };
  }, []);

  // 从SQL中提取参数
  const extractedParams = useMemo(() => {
    const regex = /\$\{(\w+)\}/g;
    const params = new Set<string>();
    let match;
    while ((match = regex.exec(sqlContent)) !== null) {
      params.add(match[1]);
    }
    return Array.from(params);
  }, [sqlContent]);

  // 分离系统参数和自定义参数
  const { systemParams, customParams } = useMemo(() => {
    const sysParams = extractedParams.filter(p => p in systemParameters);
    const custParams = extractedParams.filter(p => !(p in systemParameters));
    return { systemParams: sysParams, customParams: custParams };
  }, [extractedParams, systemParameters]);

  // 初始化表单值
  const initialValues = useMemo(() => {
    const values: any = {};

    // 系统参数默认值
    systemParams.forEach(param => {
      values[param] = systemParameters[param as keyof typeof systemParameters];
    });

    // 自定义参数默认值
    customParameters.forEach(param => {
      if (param.default_value) {
        if (param.type === 'number') {
          values[param.name] = Number(param.default_value);
        } else if (param.type === 'boolean') {
          values[param.name] = param.default_value === 'true';
        } else if (param.type === 'date' || param.type === 'datetime') {
          values[param.name] = dayjs(param.default_value);
        } else {
          values[param.name] = param.default_value;
        }
      }
    });

    return values;
  }, [systemParams, customParameters, systemParameters]);

  // 执行测试
  const handleExecute = async () => {
    if (!datasourceId) {
      setError(t('test.noDatasourceWarning'));
      return;
    }

    try {
      await form.validateFields();
      const formValues = form.getFieldsValue();

      // 构建参数对象
      const parameters: Record<string, any> = {};

      Object.keys(formValues).forEach(key => {
        const value = formValues[key];
        // 处理日期类型
        if (dayjs.isDayjs(value)) {
          // 检查是否是 datetime 类型
          const customParam = customParameters.find(p => p.name === key);
          if (customParam?.type === 'datetime') {
            parameters[key] = value.format('YYYY-MM-DD HH:mm:ss');
          } else {
            parameters[key] = value.format('YYYY-MM-DD');
          }
        } else {
          parameters[key] = value;
        }
      });

      setLoading(true);
      setError(null);
      const startTime = Date.now();

      const response = await scriptApi.test({
        sql_content: sqlContent,
        datasource_id: datasourceId,
        parameters,
      }) as any;

      const endTime = Date.now();
      setExecutionTime(endTime - startTime);

      // Check if backend returned an error
      if (response.success === false) {
        setError(response.error || t('test.failed'));
        setTestResult(null);
        setActiveTab('result');
        return;
      }

      setTestResult({
        columns: response.columns || [],
        rows: response.rows || [],
        row_count: response.row_count || 0,
      });

      setActiveTab('result');
    } catch (err: any) {
      console.error('Test execution failed:', err);
      setError(err.response?.data?.detail || err.message || t('test.failed'));
      setTestResult(null);
    } finally {
      setLoading(false);
    }
  };

  // 重置状态
  const handleClose = () => {
    form.resetFields();
    setTestResult(null);
    setError(null);
    setActiveTab('params');
    setExecutionTime(0);
    onClose();
  };

  // 渲染自定义参数输入框
  const renderCustomParamInput = (param: ScriptParameter) => {
    switch (param.type) {
      case 'number':
        return <InputNumber style={{ width: '100%' }} placeholder={t('test.paramRequired')} />;
      case 'boolean':
        return <Switch />;
      case 'date':
        return <DatePicker style={{ width: '100%' }} format="YYYY-MM-DD" />;
      case 'datetime':
        return <DatePicker showTime style={{ width: '100%' }} format="YYYY-MM-DD HH:mm:ss" />;
      default:
        return <Input placeholder={t('test.paramRequired')} />;
    }
  };

  // 生成表格列
  const tableColumns = useMemo(() => {
    if (!testResult) return [];
    return testResult.columns.map(col => ({
      title: col,
      dataIndex: col,
      key: col,
      width: 150,
      ellipsis: true,
      render: (text: any) => {
        if (text === null || text === undefined) return <Text type="secondary">NULL</Text>;
        return String(text);
      },
    }));
  }, [testResult]);

  return (
    <Modal
      title={t('test.modalTitle')}
      open={visible}
      onCancel={handleClose}
      width={900}
      footer={null}
      destroyOnClose
    >
      <Tabs activeKey={activeTab} onChange={setActiveTab}>
        {/* 参数配置 Tab */}
        <Tabs.TabPane tab={t('test.tabParams')} key="params">
          <Form
            form={form}
            layout="vertical"
            initialValues={initialValues}
          >
            {/* 系统参数 */}
            {systemParams.length > 0 && (
              <>
                <div style={{ marginBottom: 16 }}>
                  <Text strong>{t('test.systemParams')}</Text>
                  <Text type="secondary" style={{ marginLeft: 8, fontSize: 12 }}>
                    {t('test.systemParamsTooltip')}
                  </Text>
                </div>
                {systemParams.map(param => (
                  <Form.Item
                    key={param}
                    name={param}
                    label={`\${${param}}`}
                  >
                    <Input />
                  </Form.Item>
                ))}
              </>
            )}

            {/* 自定义参数 */}
            {customParams.length > 0 && (
              <>
                <div style={{ marginTop: 24, marginBottom: 16 }}>
                  <Text strong>{t('test.customParams')}</Text>
                </div>
                {customParams.map(paramName => {
                  const paramConfig = customParameters.find(p => p.name === paramName);
                  if (!paramConfig) return null;

                  return (
                    <Form.Item
                      key={paramName}
                      name={paramName}
                      label={`\${${paramName}} (${paramConfig.type})`}
                      rules={[
                        {
                          required: paramConfig.required,
                          message: t('test.paramRequired')
                        }
                      ]}
                      tooltip={paramConfig.description}
                    >
                      {renderCustomParamInput(paramConfig)}
                    </Form.Item>
                  );
                })}
              </>
            )}

            {systemParams.length === 0 && customParams.length === 0 && (
              <Alert
                message={t('test.noParams')}
                type="info"
                showIcon
              />
            )}

            <div style={{ marginTop: 24, textAlign: 'right' }}>
              <Space>
                <Button onClick={handleClose}>{t('common:cancel')}</Button>
                <Button
                  type="primary"
                  icon={<PlayCircleOutlined />}
                  onClick={handleExecute}
                  loading={loading}
                  disabled={!datasourceId}
                >
                  {loading ? t('test.executing') : t('test.execute')}
                </Button>
              </Space>
            </div>
          </Form>
        </Tabs.TabPane>

        {/* 执行结果 Tab */}
        <Tabs.TabPane tab={t('test.tabResult')} key="result">
          {!testResult && !error && (
            <Alert
              message={t('test.clickToExecute')}
              type="info"
              showIcon
              style={{ marginBottom: 16 }}
            />
          )}

          {error && (
            <Alert
              message={t('test.failed')}
              description={error}
              type="error"
              showIcon
              closable
              style={{ marginBottom: 16 }}
            />
          )}

          {testResult && (
            <>
              <Alert
                message={t('test.success')}
                description={
                  <Space direction="vertical" size={0}>
                    <Text>{t('test.rowCount')}: {testResult.row_count}</Text>
                    <Text type="secondary">
                      {t('common:executionTime')}: {executionTime}ms
                    </Text>
                  </Space>
                }
                type="success"
                showIcon
                style={{ marginBottom: 16 }}
              />

              {testResult.rows.length > 0 ? (
                <Table
                  columns={tableColumns}
                  dataSource={testResult.rows}
                  rowKey={(_, index) => index?.toString() || '0'}
                  scroll={{ x: 'max-content', y: 400 }}
                  pagination={{
                    pageSize: 20,
                    showSizeChanger: true,
                    showTotal: (total) => t('test.totalRows', { total }),
                  }}
                  size="small"
                />
              ) : (
                <Alert message={t('test.noData')} type="warning" showIcon />
              )}
            </>
          )}
        </Tabs.TabPane>
      </Tabs>
    </Modal>
  );
};

export default TestExecutionModal;
