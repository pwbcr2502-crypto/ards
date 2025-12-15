import React, { useEffect, useState } from 'react';
import { Table, Space, Typography, message, Tag, Card, Button, Modal, Input, Tooltip } from 'antd';
import {
  CheckCircleOutlined,
  CloseCircleOutlined,
  EyeOutlined,
  ScheduleOutlined,
} from '@ant-design/icons';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import dayjs from 'dayjs';
import PageHeader from '../../components/common/PageHeader';
import { reviewApi } from '../../api/review';
import { taskApi } from '../../api/task';
import { ReportTask } from '../../types/task';

const { Text } = Typography;
const { TextArea } = Input;

const TaskReview: React.FC = () => {
  const { t } = useTranslation('review');
  const { t: tc } = useTranslation('common');
  const navigate = useNavigate();

  const [loading, setLoading] = useState(false);
  const [tasks, setTasks] = useState<ReportTask[]>([]);
  const [total, setTotal] = useState(0);
  const [pagination, setPagination] = useState({ page: 1, page_size: 10 });

  const [approveModalVisible, setApproveModalVisible] = useState(false);
  const [rejectModalVisible, setRejectModalVisible] = useState(false);
  const [selectedTask, setSelectedTask] = useState<ReportTask | null>(null);
  const [comment, setComment] = useState('');
  const [actionLoading, setActionLoading] = useState(false);

  useEffect(() => {
    loadData();
  }, [pagination]);

  const loadData = async () => {
    setLoading(true);
    try {
      const response = await reviewApi.listPendingTasks(pagination) as any;
      setTasks(response.items || []);
      setTotal(response.total || 0);
    } catch (error: any) {
      message.error(error.message || tc('message.loadFailed'));
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async () => {
    if (!selectedTask) return;

    setActionLoading(true);
    try {
      await taskApi.approve(selectedTask.id, comment);
      message.success(t('taskReview.messages.approved'));
      setApproveModalVisible(false);
      setComment('');
      setSelectedTask(null);
      loadData();
    } catch (error: any) {
      message.error(error.message || tc('message.requestFailed'));
    } finally {
      setActionLoading(false);
    }
  };

  const handleReject = async () => {
    if (!selectedTask || !comment.trim()) {
      message.error(t('taskReview.modal.commentRequired'));
      return;
    }

    setActionLoading(true);
    try {
      await taskApi.reject(selectedTask.id, comment);
      message.success(t('taskReview.messages.rejected'));
      setRejectModalVisible(false);
      setComment('');
      setSelectedTask(null);
      loadData();
    } catch (error: any) {
      message.error(error.message || tc('message.requestFailed'));
    } finally {
      setActionLoading(false);
    }
  };

  const columns = [
    {
      title: t('taskReview.columns.taskName'),
      dataIndex: 'name',
      key: 'name',
      render: (text: string) => (
        <Space>
          <ScheduleOutlined />
          <Text strong>{text}</Text>
        </Space>
      ),
    },
    {
      title: t('taskReview.columns.scriptName'),
      dataIndex: 'script_name',
      key: 'script_name',
      ellipsis: true,
    },
    {
      title: t('taskReview.columns.scheduleType'),
      dataIndex: 'schedule_type',
      key: 'schedule_type',
      width: 120,
      render: (type: string) => <Tag>{type}</Tag>,
    },
    {
      title: t('taskReview.columns.submitter'),
      dataIndex: 'submitted_by_name',
      key: 'submitted_by_name',
      width: 120,
    },
    {
      title: t('taskReview.columns.submittedAt'),
      dataIndex: 'submitted_at',
      key: 'submitted_at',
      width: 180,
      render: (date: string) => date ? dayjs(date).format('YYYY-MM-DD HH:mm:ss') : '-',
    },
    {
      title: tc('common.actions'),
      key: 'actions',
      width: 140,
      fixed: 'right' as const,
      render: (_: any, record: ReportTask) => {
        // Note: In a real implementation, you would check if the script version is approved
        // For now, we'll assume it needs to be checked
        const scriptNotApproved = false; // TODO: Check actual script version status

        return (
          <Space size={4} wrap>
            <Tooltip
              title={scriptNotApproved ? t('taskReview.scriptNotApproved') : t('taskReview.actions.approve')}
              color="#fff"
              overlayInnerStyle={{ color: 'rgba(0, 0, 0, 0.88)' }}
            >
              <Button
                type="text"
                size="small"
                shape="circle"
                icon={<CheckCircleOutlined />}
                aria-label={t('taskReview.actions.approve')}
                disabled={scriptNotApproved}
                style={scriptNotApproved ? undefined : { color: '#52c41a' }}
                onClick={() => {
                  setSelectedTask(record);
                  setApproveModalVisible(true);
                }}
              />
            </Tooltip>
            <Tooltip
              title={t('taskReview.actions.reject')}
              color="#fff"
              overlayInnerStyle={{ color: 'rgba(0, 0, 0, 0.88)' }}
            >
              <Button
                type="text"
                size="small"
                shape="circle"
                danger
                icon={<CloseCircleOutlined />}
                aria-label={t('taskReview.actions.reject')}
                onClick={() => {
                  setSelectedTask(record);
                  setRejectModalVisible(true);
                }}
              />
            </Tooltip>
            <Tooltip
              title={t('taskReview.actions.viewDetails')}
              color="#fff"
              overlayInnerStyle={{ color: 'rgba(0, 0, 0, 0.88)' }}
            >
              <Button
                type="text"
                size="small"
                shape="circle"
                icon={<EyeOutlined />}
                aria-label={t('taskReview.actions.viewDetails')}
                onClick={() => navigate(`/tasks/${record.id}`)}
                style={{ color: '#40a9ff' }}
              />
            </Tooltip>
          </Space>
        );
      },
    },
  ];

  return (
    <>
      <PageHeader
        title={t('taskReview.title')}
        description={t('taskReview.description')}
      />

      <Card>
        <Table
          loading={loading}
          columns={columns}
          dataSource={tasks}
          rowKey="id"
          pagination={{
            current: pagination.page,
            pageSize: pagination.page_size,
            total,
            showSizeChanger: true,
            showTotal: (total) => tc('pagination.total', { total }),
            onChange: (page, page_size) => setPagination({ page, page_size }),
          }}
          locale={{
            emptyText: t('taskReview.noData'),
          }}
        />
      </Card>

      {/* Approve Modal */}
      <Modal
        title={t('taskReview.modal.approveTitle')}
        open={approveModalVisible}
        onOk={handleApprove}
        onCancel={() => {
          setApproveModalVisible(false);
          setComment('');
          setSelectedTask(null);
        }}
        confirmLoading={actionLoading}
      >
        <p>{t('taskReview.modal.confirmApprove')}</p>
        <TextArea
          rows={4}
          placeholder={t('taskReview.modal.commentLabel')}
          value={comment}
          onChange={(e) => setComment(e.target.value)}
        />
      </Modal>

      {/* Reject Modal */}
      <Modal
        title={t('taskReview.modal.rejectTitle')}
        open={rejectModalVisible}
        onOk={handleReject}
        onCancel={() => {
          setRejectModalVisible(false);
          setComment('');
          setSelectedTask(null);
        }}
        confirmLoading={actionLoading}
      >
        <p>{t('taskReview.modal.confirmReject')}</p>
        <TextArea
          rows={4}
          placeholder={t('taskReview.modal.commentLabel') + ' *'}
          value={comment}
          onChange={(e) => setComment(e.target.value)}
          required
        />
      </Modal>
    </>
  );
};

export default TaskReview;
