import React, { useEffect, useState } from 'react';
import { Table, Space, Typography, message, Tag, Card, Button, Modal, Input, Tooltip } from 'antd';
import {
  CheckCircleOutlined,
  CloseCircleOutlined,
  FileTextOutlined,
} from '@ant-design/icons';
import { useTranslation } from 'react-i18next';
import dayjs from 'dayjs';
import PageHeader from '../../components/common/PageHeader';
import { reviewApi } from '../../api/review';
import { scriptApi } from '../../api/script';
import { ScriptVersion } from '../../types/script';

const { Text } = Typography;
const { TextArea } = Input;

const ScriptReview: React.FC = () => {
  const { t } = useTranslation('review');
  const { t: tc } = useTranslation('common');

  const [loading, setLoading] = useState(false);
  const [scripts, setScripts] = useState<ScriptVersion[]>([]);
  const [total, setTotal] = useState(0);
  const [pagination, setPagination] = useState({ page: 1, page_size: 10 });

  const [approveModalVisible, setApproveModalVisible] = useState(false);
  const [rejectModalVisible, setRejectModalVisible] = useState(false);
  const [selectedScript, setSelectedScript] = useState<ScriptVersion | null>(null);
  const [comment, setComment] = useState('');
  const [actionLoading, setActionLoading] = useState(false);

  useEffect(() => {
    loadData();
  }, [pagination]);

  const loadData = async () => {
    setLoading(true);
    try {
      const response = await reviewApi.listPendingScripts(pagination) as any;
      setScripts(response.items || []);
      setTotal(response.total || 0);
    } catch (error: any) {
      message.error(error.message || tc('message.loadFailed'));
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async () => {
    if (!selectedScript) return;

    setActionLoading(true);
    try {
      await scriptApi.approveVersion(selectedScript.script_id, selectedScript.id, comment);
      message.success(t('scriptReview.messages.approved'));
      setApproveModalVisible(false);
      setComment('');
      setSelectedScript(null);
      loadData();
    } catch (error: any) {
      message.error(error.message || tc('message.requestFailed'));
    } finally {
      setActionLoading(false);
    }
  };

  const handleReject = async () => {
    if (!selectedScript || !comment.trim()) {
      message.error(t('scriptReview.modal.commentRequired'));
      return;
    }

    setActionLoading(true);
    try {
      await scriptApi.rejectVersion(selectedScript.script_id, selectedScript.id, comment);
      message.success(t('scriptReview.messages.rejected'));
      setRejectModalVisible(false);
      setComment('');
      setSelectedScript(null);
      loadData();
    } catch (error: any) {
      message.error(error.message || tc('message.requestFailed'));
    } finally {
      setActionLoading(false);
    }
  };

  const columns = [
    {
      title: t('scriptReview.columns.scriptName'),
      dataIndex: 'script_name',
      key: 'script_name',
      render: (text: string) => (
        <Space>
          <FileTextOutlined />
          <Text strong>{text}</Text>
        </Space>
      ),
    },
    {
      title: t('scriptReview.columns.version'),
      dataIndex: 'version',
      key: 'version',
      width: 100,
      render: (version: number) => <Tag color="blue">v{version}</Tag>,
    },
    {
      title: t('scriptReview.columns.changeDescription'),
      dataIndex: 'change_description',
      key: 'change_description',
      ellipsis: true,
    },
    {
      title: t('scriptReview.columns.submitter'),
      dataIndex: 'submitted_by_name',
      key: 'submitted_by_name',
      width: 120,
    },
    {
      title: t('scriptReview.columns.submittedAt'),
      dataIndex: 'submitted_at',
      key: 'submitted_at',
      width: 180,
      render: (date: string) => date ? dayjs(date).format('YYYY-MM-DD HH:mm:ss') : '-',
    },
    {
      title: tc('common.actions'),
      key: 'actions',
      width: 96,
      fixed: 'right' as const,
      render: (_: any, record: ScriptVersion) => (
        <Space size={4} wrap>
          <Tooltip title={t('scriptReview.actions.approve')}>
            <Button
              type="text"
              size="small"
              shape="circle"
              icon={<CheckCircleOutlined />}
              aria-label={t('scriptReview.actions.approve')}
              style={{ color: '#52c41a' }}
              onClick={() => {
                setSelectedScript(record);
                setApproveModalVisible(true);
              }}
            />
          </Tooltip>
          <Tooltip title={t('scriptReview.actions.reject')}>
            <Button
              type="text"
              size="small"
              shape="circle"
              danger
              icon={<CloseCircleOutlined />}
              aria-label={t('scriptReview.actions.reject')}
              onClick={() => {
                setSelectedScript(record);
                setRejectModalVisible(true);
              }}
            />
          </Tooltip>
        </Space>
      ),
    },
  ];

  return (
    <>
      <PageHeader
        title={t('scriptReview.title')}
        description={t('scriptReview.description')}
      />

      <Card>
        <Table
          loading={loading}
          columns={columns}
          dataSource={scripts}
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
            emptyText: t('scriptReview.noData'),
          }}
        />
      </Card>

      {/* Approve Modal */}
      <Modal
        title={t('scriptReview.modal.approveTitle')}
        open={approveModalVisible}
        onOk={handleApprove}
        onCancel={() => {
          setApproveModalVisible(false);
          setComment('');
          setSelectedScript(null);
        }}
        confirmLoading={actionLoading}
      >
        <p>{t('scriptReview.modal.confirmApprove')}</p>
        <TextArea
          rows={4}
          placeholder={t('scriptReview.modal.commentLabel')}
          value={comment}
          onChange={(e) => setComment(e.target.value)}
        />
      </Modal>

      {/* Reject Modal */}
      <Modal
        title={t('scriptReview.modal.rejectTitle')}
        open={rejectModalVisible}
        onOk={handleReject}
        onCancel={() => {
          setRejectModalVisible(false);
          setComment('');
          setSelectedScript(null);
        }}
        confirmLoading={actionLoading}
      >
        <p>{t('scriptReview.modal.confirmReject')}</p>
        <TextArea
          rows={4}
          placeholder={t('scriptReview.modal.commentLabel') + ' *'}
          value={comment}
          onChange={(e) => setComment(e.target.value)}
          required
        />
      </Modal>
    </>
  );
};

export default ScriptReview;
