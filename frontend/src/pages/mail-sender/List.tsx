import React, { useEffect, useState } from 'react';
import { Card, Table, Tag, message, Modal, Input, Space } from 'antd';
import { EditOutlined, DeleteOutlined, SendOutlined, StarFilled } from '@ant-design/icons';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import dayjs from 'dayjs';
import PageHeader from '../../components/common/PageHeader';
import FilterBar from '../../components/common/FilterBar';
import StatusTag from '../../components/common/StatusTag';
import RowActions, { ActionItem } from '../../components/common/RowActions';
import { mailSenderApi } from '../../api/mailSender';
import { MailSender } from '../../types/mailSender';


const MailSenderList: React.FC = () => {
  const { t } = useTranslation('mailSender');
  const { t: tc } = useTranslation('common');
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [senders, setSenders] = useState<MailSender[]>([]);
  const [total, setTotal] = useState(0);
  const [pagination, setPagination] = useState({ page: 1, page_size: 10 });
  const [filters, setFilters] = useState<{ search?: string; status?: string }>({});
  const [testModal, setTestModal] = useState<{ open: boolean; id?: number }>({ open: false });
  const [testEmail, setTestEmail] = useState('');

  useEffect(() => {
    loadData();
  }, [pagination, filters]);

  const loadData = async () => {
    setLoading(true);
    try {
      const response: any = await mailSenderApi.list({ ...pagination, ...filters });
      setSenders(response.items || []);
      setTotal(response.total || 0);
    } catch (error) {
      console.error('Failed to load mail senders:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await mailSenderApi.delete(id);
      message.success(t('list.deleteSuccess'));
      loadData();
    } catch (error) {
      console.error('Failed to delete mail sender:', error);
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

  const openTestModal = (id: number) => {
    setTestEmail('');
    setTestModal({ open: true, id });
  };

  const submitTest = async () => {
    if (!testModal.id || !testEmail) {
      message.warning(t('list.testPlaceholder'));
      return;
    }
    try {
      await mailSenderApi.test(testModal.id, { to_email: testEmail });
      message.success(t('list.testSuccess'));
      setTestModal({ open: false });
    } catch (error) {
      console.error('Test mail failed', error);
    }
  };

  const columns = [
    {
      title: t('list.table.name'),
      dataIndex: 'name',
      key: 'name',
      render: (_: any, record: MailSender) => (
        <Space size={4}>
          <span style={{ fontWeight: 500 }}>{record.name}</span>
          {record.is_default && <Tag color="gold" icon={<StarFilled />}>{t('list.table.default')}</Tag>}
        </Space>
      ),
    },
    {
      title: t('list.table.email'),
      dataIndex: 'email',
      key: 'email',
      render: (text: string) => <span className="cell-primary">{text}</span>,
    },
    {
      title: t('list.table.displayName'),
      dataIndex: 'display_name',
      key: 'display_name',
      render: (text: string) => text || '-',
    },
    {
      title: t('list.table.replyTo'),
      dataIndex: 'reply_to',
      key: 'reply_to',
      render: (text: string) => text || '-',
    },
    {
      title: t('list.table.status'),
      dataIndex: 'is_active',
      key: 'is_active',
      width: 110,
      render: (_: any, record: MailSender) => <StatusTag status={record.is_active ? 'active' : 'inactive'} />,
    },
    {
      title: t('list.table.updatedAt'),
      dataIndex: 'updated_at',
      key: 'updated_at',
      width: 170,
      render: (text: string) => dayjs(text).format('YYYY-MM-DD HH:mm'),
    },
    {
      title: t('list.table.actions'),
      key: 'actions',
      width: 220,
      render: (_: any, record: MailSender) => {
        const actions: ActionItem[] = [
          {
            key: 'test',
            icon: <SendOutlined />,
            label: t('list.test'),
            onClick: () => openTestModal(record.id),
          },
          {
            key: 'edit',
            icon: <EditOutlined />,
            label: t('list.table.edit'),
            onClick: () => navigate(`/mail-senders/edit/${record.id}`),
          },
          {
            key: 'delete',
            icon: <DeleteOutlined />,
            label: t('list.table.delete'),
            danger: true,
            confirm: true,
            confirmTitle: t('list.deleteConfirm'),
            onClick: () => handleDelete(record.id),
          },
        ];
        return <RowActions actions={actions} />;
      },
    },
  ];

  return (
    <div style={{ padding: 24 }}>
      <PageHeader
        title={t('list.title')}
        description={t('list.description')}
        actionText={t('list.createButton')}
        onAction={() => navigate('/mail-senders/create')}
      />

      <FilterBar
        filters={[
          {
            name: 'search',
            label: t('list.filter.name'),
            type: 'input',
            placeholder: t('list.filter.namePlaceholder'),
          },
          {
            name: 'status',
            label: t('list.filter.status'),
            type: 'select',
            options: [
              { label: tc('status.active'), value: 'active' },
              { label: tc('status.inactive'), value: 'inactive' },
            ],
            placeholder: tc('placeholder.pleaseSelect', { field: t('list.filter.status') }),
          },
        ]}
        onSearch={handleSearch}
        onReset={handleReset}
      />

      <Card>
        <Table
          rowKey="id"
          loading={loading}
          columns={columns}
          dataSource={senders}
          pagination={{
            current: pagination.page,
            pageSize: pagination.page_size,
            total,
            showSizeChanger: true,
            showTotal: (t) => tc('pagination.total', { total: t }),
            onChange: (page, pageSize) => setPagination({ page, page_size: pageSize }),
          }}
        />
      </Card>

      <Modal
        open={testModal.open}
        title={t('list.test')}
        onOk={submitTest}
        onCancel={() => setTestModal({ open: false })}
        okText={tc('buttons.confirm')}
        cancelText={tc('buttons.cancel')}
      >
        <Input
          value={testEmail}
          onChange={(e) => setTestEmail(e.target.value)}
          placeholder={t('list.testPlaceholder')}
        />
      </Modal>
    </div>
  );
};

export default MailSenderList;
