import React, { useEffect, useState } from 'react';
import { Table, Space, Typography, message, Tag, Empty, Card, Row, Col, Statistic } from 'antd';
import {
  PlayCircleOutlined,
  EyeOutlined,
  DeleteOutlined,
  ClockCircleOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined,
  FileTextOutlined,
  PauseCircleOutlined,
  ExclamationCircleOutlined
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import dayjs from 'dayjs';
import PageHeader from '../../components/common/PageHeader';
import FilterBar from '../../components/common/FilterBar';
import TypeTag from '../../components/common/TypeTag';
import RowActions, { ActionItem } from '../../components/common/RowActions';
import { taskApi } from '../../api/task';
import { ReportTask, TaskStats, TaskStatus } from '../../types/task';
import { useUserStore } from '../../stores/userStore';

const { Text } = Typography;

// Status color mapping
const statusColors: Record<TaskStatus, string> = {
  draft: 'default',
  pending_approval: 'orange',
  rejected: 'red',
  active: 'green',
  inactive: 'default',
  pending_delete: 'volcano',
};

const TaskList: React.FC = () => {
  const navigate = useNavigate();
  const { t } = useTranslation('task');
  const { t: tc } = useTranslation('common');
  const { t: tScript } = useTranslation('script');
  const { canEdit, canExecute, isAdmin } = useUserStore();

  // Helper function to parse cron expression to human-readable text
  const parseCronExpression = (cron: string | undefined): string => {
    if (!cron) return t('list.cron.notConfigured');

    const parts = cron.trim().split(/\s+/);
    if (parts.length < 5) return cron;

    const [minute, hour, dayOfMonth, month, dayOfWeek] = parts;

    if (minute === '0' && hour === '0' && dayOfMonth === '*' && month === '*' && dayOfWeek === '*') {
      return t('list.cron.daily', { time: '00:00' });
    }
    if (minute === '0' && hour !== '*' && dayOfMonth === '*' && month === '*' && dayOfWeek === '*') {
      return t('list.cron.daily', { time: `${hour.padStart(2, '0')}:00` });
    }
    if (minute !== '*' && hour !== '*' && dayOfMonth === '*' && month === '*' && dayOfWeek === '*') {
      return t('list.cron.daily', { time: `${hour.padStart(2, '0')}:${minute.padStart(2, '0')}` });
    }
    if (dayOfWeek !== '*' && dayOfMonth === '*') {
      const days = [
        t('list.cron.sunday'),
        t('list.cron.monday'),
        t('list.cron.tuesday'),
        t('list.cron.wednesday'),
        t('list.cron.thursday'),
        t('list.cron.friday'),
        t('list.cron.saturday')
      ];
      const dayNum = parseInt(dayOfWeek);
      const time = `${hour.padStart(2, '0')}:${minute.padStart(2, '0')}`;
      return t('list.cron.weekly', { day: days[dayNum] || '', time });
    }

    return cron;
  };

  const [loading, setLoading] = useState(false);
  const [tasks, setTasks] = useState<ReportTask[]>([]);
  const [total, setTotal] = useState(0);
  const [stats, setStats] = useState<TaskStats>({
    total: 0,
    active: 0,
    pending_approval: 0,
    draft: 0,
    rejected: 0,
    inactive: 0,
    recent_failed: 0,
    pending_delete: 0,
  });
  const [pagination, setPagination] = useState({ page: 1, page_size: 10 });
  const [filters, setFilters] = useState<any>({});

  useEffect(() => {
    loadData();
    loadStats();
  }, [pagination, filters]);

  const loadData = async () => {
    setLoading(true);
    try {
      const response = await taskApi.list({ ...pagination, ...filters }) as any;
      setTasks(response.items || []);
      setTotal(response.total || 0);
    } catch (error) {
      console.error('Failed to load tasks:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadStats = async () => {
    try {
      const response = await taskApi.stats() as any;
      if (response) {
        setStats(response);
      }
    } catch (error) {
      console.error('Failed to load stats:', error);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await taskApi.delete(id);
      message.success(t('list.deleteSuccess'));
      loadData();
      loadStats();
    } catch (error) {
      console.error('Failed to delete task:', error);
    }
  };

  const handleRequestDelete = async (id: number) => {
    try {
      await taskApi.requestDelete(id);
      message.success(t('list.requestDeleteSuccess'));
      loadData();
      loadStats();
    } catch (error) {
      console.error('Failed to request delete:', error);
    }
  };

  const handleRun = async (id: number) => {
    try {
      await taskApi.run(id);
      message.success(t('list.runSuccess'));
      loadData();
    } catch (error) {
      console.error('Failed to run task:', error);
    }
  };

  const handleSearch = (values: any) => {
    setFilters(values);
    setPagination({ ...pagination, page: 1 });
  };

  const handleReset = () => {
    setFilters({});
    setPagination({ ...pagination, page: 1 });
  };

  // Report period options
  const reportPeriodOptions = [
    { label: tScript('create.fields.reportPeriodDaily'), value: 'daily' },
    { label: tScript('create.fields.reportPeriodWeekly'), value: 'weekly' },
    { label: tScript('create.fields.reportPeriodSemiMonthly'), value: 'semi_monthly' },
    { label: tScript('create.fields.reportPeriodMonthly'), value: 'monthly' },
    { label: tScript('create.fields.reportPeriodQuarterly'), value: 'quarterly' },
    { label: tScript('create.fields.reportPeriodAnnual'), value: 'annual' },
    { label: tScript('create.fields.reportPeriodOther'), value: 'other' },
  ];

  // Target department options
  const targetDepartmentOptions = [
    { label: tScript('create.fields.targetDepartmentBusiness'), value: 'business' },
    { label: tScript('create.fields.targetDepartmentFinance'), value: 'finance' },
    { label: tScript('create.fields.targetDepartmentCompliance'), value: 'compliance' },
    { label: tScript('create.fields.targetDepartmentRisk'), value: 'risk' },
    { label: tScript('create.fields.targetDepartmentInternalAudit'), value: 'internal_audit' },
    { label: tScript('create.fields.targetDepartmentOther'), value: 'other' },
  ];

  const filterItems = [
    {
      name: 'search',
      label: t('list.filter.taskName'),
      type: 'input' as const,
      placeholder: t('list.filter.taskNamePlaceholder'),
    },
    {
      name: 'status',
      label: t('list.filter.status'),
      type: 'select' as const,
      options: [
        { label: t('status.draft'), value: 'draft' },
        { label: t('status.pending_approval'), value: 'pending_approval' },
        { label: t('status.rejected'), value: 'rejected' },
        { label: t('status.active'), value: 'active' },
        { label: t('status.inactive'), value: 'inactive' },
        { label: t('status.pending_delete'), value: 'pending_delete' },
      ],
    },
    {
      name: 'report_period',
      label: t('list.filter.reportPeriod'),
      type: 'select' as const,
      options: reportPeriodOptions,
    },
    {
      name: 'target_department',
      label: t('list.filter.targetDepartment'),
      type: 'select' as const,
      options: targetDepartmentOptions,
    },
  ];

  const columns = [
    {
      title: t('list.table.taskInfo'),
      key: 'info',
      render: (_: any, record: ReportTask) => (
        <div>
          <div style={{ fontWeight: 500, color: '#262626', marginBottom: 4 }}>
            {record.name}
          </div>
          <div style={{ fontSize: 12, color: '#8c8c8c' }}>
            {record.description || `${t('list.table.scriptId')} ${record.script_id}`}
          </div>
        </div>
      ),
    },
    {
      title: t('list.table.schedule'),
      key: 'schedule',
      width: 160,
      render: (_: any, record: ReportTask) => {
        const cron = (record as any).schedule?.cron_expression;
        const scheduleType = record.schedule_type;

        // Handle manual type
        if (scheduleType === 'manual' || (!cron && !scheduleType)) {
          return (
            <Space>
              <ClockCircleOutlined style={{ color: '#722ed1' }} />
              <Text>{t('list.cron.manual')}</Text>
            </Space>
          );
        }

        const readable = parseCronExpression(cron);
        return (
          <Space>
            <ClockCircleOutlined style={{ color: '#1890ff' }} />
            <Text>{readable}</Text>
          </Space>
        );
      },
    },
    {
      title: t('list.table.outputFormat'),
      dataIndex: 'output_format',
      key: 'output_format',
      width: 100,
      render: (format: string) => format ? <TypeTag type={format} category="format" /> : <Tag>{t('list.table.notConfigured')}</Tag>,
    },
    {
      title: t('list.table.status'),
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status: TaskStatus) => (
        <Tag color={statusColors[status] || 'default'}>
          {t(`status.${status}`)}
        </Tag>
      ),
    },
    {
      title: t('list.table.lastExecution'),
      key: 'last_execution',
      width: 150,
      render: (_: any, record: ReportTask) => {
        if (!record.last_execution_status && !record.last_execution_time) {
          return <Text type="secondary">-</Text>;
        }
        const statusIcon = record.last_execution_status === 'success'
          ? <CheckCircleOutlined style={{ color: '#52c41a' }} />
          : <CloseCircleOutlined style={{ color: '#ff4d4f' }} />;
        return (
          <Space direction="vertical" size={0}>
            <Space size={4}>
              {statusIcon}
              <Text>{record.last_execution_status === 'success' ? t('list.table.success') : t('list.table.failed')}</Text>
            </Space>
            {record.last_execution_time && (
              <Text type="secondary" style={{ fontSize: 12 }}>
                {dayjs(record.last_execution_time).format('MM-DD HH:mm')}
              </Text>
            )}
          </Space>
        );
      },
    },
    {
      title: t('list.table.nextRun'),
      dataIndex: 'next_run_at',
      key: 'next_run_at',
      width: 130,
      render: (text: string) => text ? dayjs(text).format('MM-DD HH:mm') : '-',
    },
    {
      title: t('list.table.createdAt'),
      dataIndex: 'created_at',
      key: 'created_at',
      width: 130,
      render: (text: string) => text ? dayjs(text).format('YYYY-MM-DD') : '-',
    },
    {
      title: t('list.table.creator'),
      dataIndex: 'creator_name',
      key: 'creator_name',
      width: 100,
      render: (text: string) => text || '-',
    },
    {
      title: t('list.table.actions'),
      key: 'action',
      width: 180,
      render: (_: any, record: ReportTask) => {
        const canDelete = canEdit() && record.status !== 'pending_approval';

        const actions: ActionItem[] = [
          {
            key: 'view',
            icon: <EyeOutlined />,
            label: t('list.table.detail'),
            onClick: () => navigate(`/tasks/${record.id}`),
          },
          {
            key: 'run',
            icon: <PlayCircleOutlined />,
            label: t('list.table.execute'),
            visible: canExecute() && record.status === 'active',
            onClick: () => handleRun(record.id),
          },
          {
            key: 'delete', // Admin delete
            icon: <DeleteOutlined />,
            label: t('list.table.delete'),
            danger: true,
            confirm: true,
            confirmTitle: t('list.deleteConfirm'),
            onClick: () => handleDelete(record.id),
            visible: canDelete && isAdmin(),
          },
          {
            key: 'request_delete', // Operator request delete
            icon: <DeleteOutlined />,
            label: t('list.table.requestDelete'),
            confirm: true,
            confirmTitle: t('list.requestDeleteConfirm'),
            onClick: () => handleRequestDelete(record.id),
            visible: canDelete && !isAdmin(),
          }
        ];
        return <RowActions actions={actions} />;
      },
    },
  ];

  return (
    <div className="page-container">
      <PageHeader
        title={t('list.title')}
        description={t('list.description')}
        actionText={canEdit() ? t('list.createButton') : undefined}
        onAction={canEdit() ? () => navigate('/tasks/create') : undefined}
      />

      {/* Statistics Cards */}
      <Row gutter={16} style={{ marginBottom: 16 }}>
        <Col span={6}>
          <Card size="small">
            <Statistic
              title={t('list.stats.totalTasks')}
              value={stats.total}
              prefix={<FileTextOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card size="small">
            <Statistic
              title={t('list.stats.activeTasks')}
              value={stats.active}
              prefix={<CheckCircleOutlined />}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card size="small">
            <Statistic
              title={t('list.stats.pendingApproval')}
              value={stats.pending_approval}
              prefix={<PauseCircleOutlined />}
              valueStyle={{ color: '#faad14' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card size="small">
            <Statistic
              title={t('list.stats.recentFailed')}
              value={stats.recent_failed}
              prefix={<ExclamationCircleOutlined />}
              valueStyle={{ color: '#ff4d4f' }}
            />
          </Card>
        </Col>
      </Row>

      <FilterBar filters={filterItems} onSearch={handleSearch} onReset={handleReset} />

      {/* Table Card */}
      <Card>
        <Table
          columns={columns}
          dataSource={tasks}
          rowKey="id"
          loading={loading}
          size="middle"
          locale={{
            emptyText: <Empty description={t('list.empty')} />
          }}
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

export default TaskList;
