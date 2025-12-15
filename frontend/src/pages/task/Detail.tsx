import React, { useEffect, useState } from 'react';
import { Card, Descriptions, Button, Space, Typography, Table, message, Spin, Tag, Popconfirm } from 'antd';
import { EditOutlined, PlayCircleOutlined, DeleteOutlined } from '@ant-design/icons';
import { useNavigate, useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import dayjs from 'dayjs';
import StatusTag from '../../components/common/StatusTag';
import { taskApi } from '../../api/task';
import { executionApi } from '../../api/execution';
import { ReportTask, TaskExecution } from '../../types/task';
import { useUserStore } from '../../stores/userStore';

const { Title, Text } = Typography;

const TaskDetail: React.FC = () => {
  const navigate = useNavigate();
  const { t } = useTranslation(['task', 'common']);
  const { t: tc } = useTranslation('common');
  const { id } = useParams<{ id: string }>();
  const { canEdit, canExecute, isAdmin } = useUserStore();
  const [loading, setLoading] = useState(true);
  const [task, setTask] = useState<ReportTask | null>(null);
  const [executions, setExecutions] = useState<TaskExecution[]>([]);

  useEffect(() => {
    if (id) {
      loadData();
    }
  }, [id]);

  const loadData = async () => {
    setLoading(true);
    try {
      const [taskResponse, executionResponse] = await Promise.all([
        taskApi.get(Number(id)),
        executionApi.list({ task_id: Number(id), page: 1, page_size: 10 }),
      ]) as any[];
      setTask(taskResponse);
      setExecutions(executionResponse.items || []);
    } catch (error) {
      console.error('Failed to load task detail:', error);
      message.error(t('task:detail.loadFailed'));
    } finally {
      setLoading(false);
    }
  };

  const handleRun = async () => {
    try {
      await taskApi.run(Number(id));
      message.success(t('task:detail.runSuccess'));
      loadData();
    } catch (error) {
      console.error('Failed to run task:', error);
    }
  };

  const handleDelete = async () => {
    try {
      await taskApi.delete(Number(id));
      message.success(t('task:list.deleteSuccess'));
      navigate('/tasks');
    } catch (error) {
      console.error('Failed to delete task:', error);
    }
  };

  const handleRequestDelete = async () => {
    try {
      await taskApi.requestDelete(Number(id));
      message.success(t('task:list.requestDeleteSuccess'));
      loadData();
    } catch (error) {
      console.error('Failed to request delete:', error);
    }
  };

  const executionColumns = [
    {
      title: t('task:detail.columns.executionId'),
      dataIndex: 'id',
      key: 'id',
    },
    {
      title: t('task:detail.columns.status'),
      dataIndex: 'status',
      key: 'status',
      render: (status: TaskExecution['status']) => <StatusTag status={status} />,
    },
    {
      title: t('task:detail.columns.startedAt'),
      dataIndex: 'started_at',
      key: 'started_at',
      render: (text: string) => text ? dayjs(text).format('YYYY-MM-DD HH:mm:ss') : '-',
    },
    {
      title: t('task:detail.columns.completedAt'),
      dataIndex: 'completed_at',
      key: 'completed_at',
      render: (text: string) => text ? dayjs(text).format('YYYY-MM-DD HH:mm:ss') : '-',
    },
    {
      title: t('task:detail.columns.duration'),
      dataIndex: 'duration',
      key: 'duration',
      render: (duration: number) => duration ? duration.toFixed(2) : '-',
    },
    {
      title: t('task:detail.columns.action'),
      key: 'action',
      render: (_: any, record: TaskExecution) => (
        <Button
          type="link"
          onClick={() => navigate(`/executions/${record.id}`)}
        >
          {t('task:detail.columns.viewDetail')}
        </Button>
      ),
    },
  ];

  if (loading) {
    return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  }

  if (!task) {
    return <div>{t('task:detail.notFound')}</div>;
  }

  const scheduleTypeMap: Record<string, string> = {
    manual: t('task:create.schedule.manual'),
    once: t('task:create.schedule.once'),
    daily: t('task:create.schedule.daily'),
    weekly: t('task:create.schedule.weekly'),
    monthly: t('task:create.schedule.monthly'),
    cron: t('task:create.schedule.cron'),
  };

  return (
    <div style={{ padding: 24 }}>
      {/* Page Header */}
      <div style={{ marginBottom: 24, display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <Title level={4} style={{ marginBottom: 8, marginTop: 0 }}>{t('task:detail.title')}</Title>
          <Text type="secondary">{t('task:detail.description')}</Text>
        </div>
        <Space>
          {/* Execute button: visible if canExecute AND task is active */}
          {canExecute() && task.status === 'active' && (
            <Button
              type="primary"
              icon={<PlayCircleOutlined />}
              onClick={handleRun}
            >
              {t('task:detail.buttons.execute')}
            </Button>
          )}
          {/* Edit button: only visible if canEdit */}
          {canEdit() && (
            <Button
              icon={<EditOutlined />}
              onClick={() => navigate(`/tasks/edit/${task.id}`)}
            >
              {t('task:detail.buttons.edit')}
            </Button>
          )}
          {/* Delete button: Admin can delete directly, Operator needs to request */}
          {canEdit() && (
            isAdmin() ? (
              <Popconfirm
                title={t('task:list.deleteConfirm')}
                onConfirm={handleDelete}
                okText={tc('common.confirm')}
                cancelText={tc('common.cancel')}
              >
                <Button
                  danger
                  icon={<DeleteOutlined />}
                >
                  {t('task:list.table.delete')}
                </Button>
              </Popconfirm>
            ) : (
              <Popconfirm
                title={t('task:list.requestDeleteConfirm')}
                onConfirm={handleRequestDelete}
                okText={tc('common.confirm')}
                cancelText={tc('common.cancel')}
              >
                <Button
                  icon={<DeleteOutlined />}
                  style={{ color: '#faad14', borderColor: '#faad14' }}
                >
                  {t('task:list.table.requestDelete')}
                </Button>
              </Popconfirm>
            )
          )}
        </Space>
      </div>

      <Card title={t('task:detail.sections.basic')} style={{ marginBottom: 24 }}>
        <Descriptions column={2}>
          <Descriptions.Item label={t('task:detail.fields.name')}>{task.name}</Descriptions.Item>
          <Descriptions.Item label={t('task:detail.fields.status')}>
            <StatusTag status={task.status} />
          </Descriptions.Item>
          <Descriptions.Item label={t('task:detail.fields.script')}>{task.script_name}</Descriptions.Item>
          <Descriptions.Item label={t('task:detail.fields.scheduleType')}>
            <Tag>{scheduleTypeMap[task.schedule_type]}</Tag>
          </Descriptions.Item>
          <Descriptions.Item label={t('task:detail.fields.exportFormat')}>{task.export_format?.toUpperCase() || '-'}</Descriptions.Item>
          {task.email_config && (
            <>
              <Descriptions.Item label={t('task:detail.fields.emailSender')}>
                {task.email_config.mail_sender_name || task.email_config.mail_sender_email || '-'}
              </Descriptions.Item>
              <Descriptions.Item label={t('task:detail.fields.toGroups')}>
                {task.email_config.to_group_names?.join(', ') || '-'}
              </Descriptions.Item>
              <Descriptions.Item label={t('task:detail.fields.ccGroups')}>
                {task.email_config.cc_group_names?.join(', ') || '-'}
              </Descriptions.Item>
              <Descriptions.Item label={t('task:detail.fields.emailRecipients')}>
                {task.email_config.recipients || '-'}
              </Descriptions.Item>
              <Descriptions.Item label={t('task:detail.fields.ccRecipients')}>
                {task.email_config.cc_recipients || '-'}
              </Descriptions.Item>
            </>
          )}
          <Descriptions.Item label={t('task:detail.fields.lastRunAt')}>
            {task.last_execution_time ? dayjs(task.last_execution_time).format('YYYY-MM-DD HH:mm:ss') : '-'}
          </Descriptions.Item>
          <Descriptions.Item label={t('task:detail.fields.nextRunAt')}>
            {task.next_run_at ? dayjs(task.next_run_at).format('YYYY-MM-DD HH:mm:ss') : '-'}
          </Descriptions.Item>
          <Descriptions.Item label={t('task:detail.fields.createdAt')}>
            {dayjs(task.created_at).format('YYYY-MM-DD HH:mm:ss')}
          </Descriptions.Item>
          <Descriptions.Item label={t('task:detail.fields.description')} span={2}>
            {task.description || '-'}
          </Descriptions.Item>
        </Descriptions>
      </Card>

      {task.parameters && Object.keys(task.parameters).length > 0 && (
        <Card title={t('task:detail.sections.parameters')} style={{ marginBottom: 24 }}>
          <Descriptions column={2}>
            {Object.entries(task.parameters).map(([key, value]) => (
              <Descriptions.Item key={key} label={key}>
                {String(value)}
              </Descriptions.Item>
            ))}
          </Descriptions>
        </Card>
      )}

      <Card title={t('task:detail.sections.executions')}>
        <Table
          columns={executionColumns}
          dataSource={executions}
          rowKey="id"
          pagination={false}
        />
      </Card>
    </div>
  );
};

export default TaskDetail;
