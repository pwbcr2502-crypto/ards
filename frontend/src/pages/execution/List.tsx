import React, { useEffect, useState } from 'react';
import { Table, Card, message, Form } from 'antd';
import { EyeOutlined, StopOutlined, ReloadOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import dayjs from 'dayjs';
import PageHeader from '../../components/common/PageHeader';
import FilterBar from '../../components/common/FilterBar';
import StatusTag from '../../components/common/StatusTag';
import RowActions, { ActionItem } from '../../components/common/RowActions';
import { executionApi } from '../../api/execution';
import { TaskExecution } from '../../types/task';


const ExecutionList: React.FC = () => {
  const navigate = useNavigate();
  const { t } = useTranslation('execution');
  const { t: tc } = useTranslation('common');
  const { t: tScript } = useTranslation('script');

  // Report period options (reuse from script)
  const reportPeriodOptions = [
    { label: tScript('create.fields.reportPeriodDaily'), value: 'daily' },
    { label: tScript('create.fields.reportPeriodWeekly'), value: 'weekly' },
    { label: tScript('create.fields.reportPeriodSemiMonthly'), value: 'semi_monthly' },
    { label: tScript('create.fields.reportPeriodMonthly'), value: 'monthly' },
    { label: tScript('create.fields.reportPeriodQuarterly'), value: 'quarterly' },
    { label: tScript('create.fields.reportPeriodAnnual'), value: 'annual' },
    { label: tScript('create.fields.reportPeriodOther'), value: 'other' },
  ];

  // Target department options (reuse from script)
  const targetDepartmentOptions = [
    { label: tScript('create.fields.targetDepartmentBusiness'), value: 'business' },
    { label: tScript('create.fields.targetDepartmentFinance'), value: 'finance' },
    { label: tScript('create.fields.targetDepartmentCompliance'), value: 'compliance' },
    { label: tScript('create.fields.targetDepartmentRisk'), value: 'risk' },
    { label: tScript('create.fields.targetDepartmentInternalAudit'), value: 'internal_audit' },
    { label: tScript('create.fields.targetDepartmentOther'), value: 'other' },
  ];
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [executions, setExecutions] = useState<TaskExecution[]>([]);
  const [total, setTotal] = useState(0);
  const [pagination, setPagination] = useState({ page: 1, page_size: 10 });
  const [filters, setFilters] = useState<any>({});

  useEffect(() => {
    loadData();
  }, [pagination, filters]);

  const loadData = async () => {
    setLoading(true);
    try {
      const response = await executionApi.list({ ...pagination, ...filters }) as any;
      setExecutions(response.items || []);
      setTotal(response.total || 0);
    } catch (error) {
      console.error('Failed to load executions:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = async (id: number) => {
    try {
      await executionApi.cancel(id);
      message.success(t('list.cancelSuccess'));
      loadData();
    } catch (error) {
      console.error('Failed to cancel execution:', error);
    }
  };

  const handleRetry = async (id: number) => {
    try {
      await executionApi.retry(id);
      message.success(t('list.retrySuccess'));
      loadData();
    } catch (error) {
      console.error('Failed to retry execution:', error);
    }
  };

  const handleSearch = (values: any) => {
    setFilters(values);
    setPagination({ ...pagination, page: 1 });
  };

  const handleReset = () => {
    form.resetFields();
    setFilters({});
    setPagination({ ...pagination, page: 1 });
  };

  const columns = [
    {
      title: t('list.table.executionId'),
      dataIndex: 'id',
      key: 'id',
      width: 80,
    },
    {
      title: t('list.table.taskName'),
      dataIndex: 'task_name',
      key: 'task_name',
    },
    {
      title: t('list.table.status'),
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status: TaskExecution['status']) => <StatusTag status={status} />,
    },
    {
      title: t('list.table.startedAt'),
      dataIndex: 'started_at',
      key: 'started_at',
      width: 170,
      render: (text: string) => text ? dayjs(text).format('YYYY-MM-DD HH:mm:ss') : '-',
    },
    {
      title: t('list.table.completedAt'),
      dataIndex: 'completed_at',
      key: 'completed_at',
      width: 170,
      render: (text: string) => text ? dayjs(text).format('YYYY-MM-DD HH:mm:ss') : '-',
    },
    {
      title: t('list.table.duration'),
      dataIndex: 'duration',
      key: 'duration',
      width: 90,
      render: (duration: number) => duration ? duration.toFixed(2) : '-',
    },
    {
      title: t('list.table.rowsAffected'),
      dataIndex: 'rows_affected',
      key: 'rows_affected',
      width: 90,
      render: (rows: number) => rows || '-',
    },
    {
      title: t('list.table.actions'),
      key: 'action',
      width: 150,
      render: (_: any, record: TaskExecution) => {
        const actions: ActionItem[] = [
          {
            key: 'view',
            icon: <EyeOutlined />,
            label: t('list.table.detail'),
            onClick: () => navigate(`/executions/${record.id}`),
          },
          {
            key: 'cancel',
            icon: <StopOutlined />,
            label: t('list.table.cancel'),
            danger: true,
            confirm: true,
            confirmTitle: t('list.cancelConfirm'),
            onClick: () => handleCancel(record.id),
            visible: record.status === 'running',
          },
          {
            key: 'retry',
            icon: <ReloadOutlined />,
            label: t('list.table.retry'),
            onClick: () => handleRetry(record.id),
            visible: record.status === 'failed',
          },
        ];
        return <RowActions actions={actions} />;
      },
    },
  ];

  return (
    <div style={{ padding: 24 }}>
      {/* Page Header */}
      {/* Page Header */}
      <PageHeader
        title={t('list.title')}
        description={t('list.description')}
      />

      {/* Filter Card */}
      <FilterBar
        filters={[
          {
            name: 'task_name',
            label: t('list.filter.taskName'),
            type: 'input',
            placeholder: t('list.filter.taskNamePlaceholder'),
          },
          {
            name: 'status',
            label: t('list.filter.status'),
            type: 'select',
            options: [
              { label: t('list.statusOptions.pending'), value: 'pending' },
              { label: t('list.statusOptions.running'), value: 'running' },
              { label: t('list.statusOptions.success'), value: 'success' },
              { label: t('list.statusOptions.failed'), value: 'failed' },
              { label: t('list.statusOptions.cancelled'), value: 'cancelled' },
            ],
            placeholder: tc('placeholders.selectStatus'),
          },
          {
            name: 'report_period',
            label: t('list.filter.reportPeriod'),
            type: 'select',
            options: reportPeriodOptions,
            placeholder: t('list.filter.reportPeriodPlaceholder'),
          },
          {
            name: 'target_department',
            label: t('list.filter.targetDepartment'),
            type: 'select',
            options: targetDepartmentOptions,
            placeholder: t('list.filter.targetDepartmentPlaceholder'),
          },
        ]}
        onSearch={handleSearch}
        onReset={handleReset}
      />

      {/* Table Card */}
      <Card>
        <Table
          columns={columns}
          dataSource={executions}
          rowKey="id"
          loading={loading}
          size="middle"
          pagination={{
            current: pagination.page,
            pageSize: pagination.page_size,
            total: total,
            showSizeChanger: true,
            showTotal: (total) => tc('pagination.total', { total }),
            onChange: (page, page_size) => setPagination({ page, page_size }),
          }}
        />
      </Card>
    </div>
  );
};

export default ExecutionList;
