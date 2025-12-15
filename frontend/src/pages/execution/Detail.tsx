import React, { useEffect, useState } from 'react';
import { Card, Descriptions, Button, Space, Typography, Alert, Spin, message } from 'antd';
import { DownloadOutlined, ReloadOutlined } from '@ant-design/icons';
import { useParams, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import dayjs from 'dayjs';
import StatusTag from '../../components/common/StatusTag';
import { executionApi } from '../../api/execution';
import { TaskExecution } from '../../types/task';

const { Title, Text } = Typography;

const ExecutionDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { t } = useTranslation(['execution', 'common']);
  const [loading, setLoading] = useState(true);
  const [execution, setExecution] = useState<TaskExecution | null>(null);

  useEffect(() => {
    if (id) {
      loadData();
    }
  }, [id]);

  const loadData = async () => {
    setLoading(true);
    try {
      const response = await executionApi.get(Number(id)) as any;
      setExecution(response);
    } catch (error) {
      console.error('Failed to load execution detail:', error);
      message.error(t('execution:detail.loadFailed'));
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = async () => {
    try {
      const response = await executionApi.download(Number(id));
      const url = window.URL.createObjectURL(new Blob([response as any]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `report_${id}.xlsx`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      message.success(t('execution:detail.downloadSuccess'));
    } catch (error) {
      console.error('Failed to download file:', error);
    }
  };

  const handleRetry = async () => {
    try {
      await executionApi.retry(Number(id));
      message.success(t('execution:list.retrySuccess'));
      navigate('/executions');
    } catch (error) {
      console.error('Failed to retry execution:', error);
    }
  };

  if (loading) {
    return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  }

  if (!execution) {
    return <div>{t('execution:detail.notFound')}</div>;
  }

  return (
    <div style={{ padding: 24 }}>
      {/* Page Header */}
      <div style={{ marginBottom: 24, display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <Title level={4} style={{ marginBottom: 8, marginTop: 0 }}>{t('execution:detail.title')}</Title>
          <Text type="secondary">{t('execution:detail.description')}</Text>
        </div>
        <Space>
          {execution.status === 'success' && execution.export_file_path && (
            <Button
              type="primary"
              icon={<DownloadOutlined />}
              onClick={handleDownload}
            >
              {t('execution:detail.buttons.download')}
            </Button>
          )}
          {execution.status === 'failed' && (
            <Button
              icon={<ReloadOutlined />}
              onClick={handleRetry}
            >
              {t('execution:detail.buttons.retry')}
            </Button>
          )}
        </Space>
      </div>

      {execution.error_message && (
        <Alert
          message={t('execution:detail.alerts.error')}
          description={execution.error_message}
          type="error"
          showIcon
          style={{ marginBottom: 24 }}
        />
      )}

      <Card title={t('execution:detail.sections.info')}>
        <Descriptions column={2}>
          <Descriptions.Item label={t('execution:detail.fields.executionId')}>{execution.id}</Descriptions.Item>
          <Descriptions.Item label={t('execution:detail.fields.status')}>
            <StatusTag status={execution.status} />
          </Descriptions.Item>
          <Descriptions.Item label={t('execution:detail.fields.taskName')}>{execution.task_name}</Descriptions.Item>
          <Descriptions.Item label={t('execution:detail.fields.startedAt')}>
            {execution.started_at ? dayjs(execution.started_at).format('YYYY-MM-DD HH:mm:ss') : '-'}
          </Descriptions.Item>
          <Descriptions.Item label={t('execution:detail.fields.completedAt')}>
            {execution.completed_at ? dayjs(execution.completed_at).format('YYYY-MM-DD HH:mm:ss') : '-'}
          </Descriptions.Item>
          <Descriptions.Item label={t('execution:detail.fields.duration')}>
            {execution.duration ? `${execution.duration.toFixed(2)} ${t('execution:detail.fields.seconds')}` : '-'}
          </Descriptions.Item>
          <Descriptions.Item label={t('execution:detail.fields.rowsAffected')}>
            {execution.rows_affected || '-'}
          </Descriptions.Item>
          <Descriptions.Item label={t('execution:detail.fields.createdAt')}>
            {dayjs(execution.created_at).format('YYYY-MM-DD HH:mm:ss')}
          </Descriptions.Item>
          {execution.export_file_path && (
            <Descriptions.Item label={t('execution:detail.fields.exportFile')} span={2}>
              {execution.export_file_path}
            </Descriptions.Item>
          )}
        </Descriptions>
      </Card>
    </div>
  );
};

export default ExecutionDetail;
