import React, { useEffect, useState } from 'react';
import { Card, Table, Row, Col, Statistic } from 'antd';
import { DatabaseOutlined, CodeOutlined, ScheduleOutlined, CheckCircleOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import dayjs from 'dayjs';
import PageHeader from '../../components/common/PageHeader';
import StatusTag from '../../components/common/StatusTag';
import { executionApi } from '../../api/execution';
import { TaskExecution } from '../../types/task';

const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const { t } = useTranslation('dashboard');
  const [loading, setLoading] = useState(false);
  const [executions, setExecutions] = useState<TaskExecution[]>([]);
  const [stats, setStats] = useState({
    datasources: 0,
    scripts: 0,
    tasks: 0,
    successfulExecutions: 0,
  });

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const response = await executionApi.list({ page: 1, page_size: 10 }) as any;
      const items = response.items || [];
      setExecutions(items);

      // Get stats from API
      const statsResponse = await executionApi.getStats() as any;
      setStats({
        datasources: statsResponse.datasources || 0,
        scripts: statsResponse.scripts || 0,
        tasks: statsResponse.tasks || 0,
        successfulExecutions: statsResponse.successful_executions || items.filter((e: any) => e.status === 'success').length,
      });
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  const columns = [
    {
      title: t('table.taskName'),
      dataIndex: 'task_name',
      key: 'task_name',
      render: (text: string, record: TaskExecution) => (
        <a onClick={() => navigate(`/executions/${record.id}`)}>{text}</a>
      ),
    },
    {
      title: t('table.status'),
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status: TaskExecution['status']) => <StatusTag status={status} />,
    },
    {
      title: t('table.startedAt'),
      dataIndex: 'started_at',
      key: 'started_at',
      width: 170,
      render: (text: string) => text ? dayjs(text).format('YYYY-MM-DD HH:mm:ss') : '-',
    },
    {
      title: t('table.completedAt'),
      dataIndex: 'completed_at',
      key: 'completed_at',
      width: 170,
      render: (text: string) => text ? dayjs(text).format('YYYY-MM-DD HH:mm:ss') : '-',
    },
    {
      title: t('table.duration'),
      dataIndex: 'duration',
      key: 'duration',
      width: 100,
      render: (duration: number) => duration ? duration.toFixed(2) : '-',
    },
  ];

  return (
    <div style={{ padding: 24 }}>
      {/* Page Header */}
      <PageHeader
        title={t('title')}
        description={t('description')}
      />

      {/* Stats Cards */}
      <Row gutter={[24, 24]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title={t('stats.datasources')}
              value={stats.datasources}
              prefix={<DatabaseOutlined style={{ color: '#1890ff' }} />}
              loading={loading}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title={t('stats.scripts')}
              value={stats.scripts}
              prefix={<CodeOutlined style={{ color: '#52c41a' }} />}
              loading={loading}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title={t('stats.tasks')}
              value={stats.tasks}
              prefix={<ScheduleOutlined style={{ color: '#faad14' }} />}
              loading={loading}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title={t('stats.successfulExecutions')}
              value={stats.successfulExecutions}
              prefix={<CheckCircleOutlined style={{ color: '#52c41a' }} />}
              loading={loading}
            />
          </Card>
        </Col>
      </Row>

      {/* Recent Executions Card */}
      <Card title={t('recentExecutions.title')} extra={<a onClick={() => navigate('/executions')}>{t('recentExecutions.viewAll')}</a>}>
        <Table
          columns={columns}
          dataSource={executions}
          rowKey="id"
          loading={loading}
          size="middle"
          pagination={false}
        />
      </Card>
    </div>
  );
};

export default Dashboard;
