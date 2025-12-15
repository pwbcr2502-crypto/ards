import React, { useEffect, useState } from 'react';
import { Table, message, Card } from 'antd';
import { EditOutlined, DeleteOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import dayjs from 'dayjs';
import PageHeader from '../../components/common/PageHeader';
import FilterBar from '../../components/common/FilterBar';
import StatusTag from '../../components/common/StatusTag';
import RowActions, { ActionItem } from '../../components/common/RowActions';
import { recipientApi } from '../../api/recipient';
import { Recipient } from '../../types/recipient';


const RecipientList: React.FC = () => {
  const navigate = useNavigate();
  const { t } = useTranslation('recipient');
  const { t: tc } = useTranslation('common');
  const [loading, setLoading] = useState(false);
  const [recipients, setRecipients] = useState<Recipient[]>([]);
  const [total, setTotal] = useState(0);
  const [pagination, setPagination] = useState({ page: 1, page_size: 10 });
  const [filters, setFilters] = useState<any>({});

  useEffect(() => {
    loadData();
  }, [pagination, filters]);

  const loadData = async () => {
    setLoading(true);
    try {
      const response = await recipientApi.list({ ...pagination, ...filters }) as any;
      setRecipients(response.items || []);
      setTotal(response.total || 0);
    } catch (error) {
      console.error('Failed to load recipients:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await recipientApi.delete(id);
      message.success(t('list.deleteSuccess'));
      loadData();
    } catch (error) {
      console.error('Failed to delete recipient:', error);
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

  const columns = [
    {
      title: t('list.table.name'),
      dataIndex: 'name',
      key: 'name',
      render: (text: string) => <span style={{ fontWeight: 500 }}>{text}</span>,
    },
    {
      title: t('list.table.email'),
      dataIndex: 'email',
      key: 'email',
    },
    {
      title: t('list.table.department'),
      dataIndex: 'department',
      key: 'department',
    },
    {
      title: t('list.table.phone'),
      dataIndex: 'phone',
      key: 'phone',
    },
    {
      title: t('list.table.status'),
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status: Recipient['status']) => <StatusTag status={status || 'inactive'} />,
    },
    {
      title: t('list.table.createdAt'),
      dataIndex: 'created_at',
      key: 'created_at',
      width: 170,
      render: (text: string) => dayjs(text).format('YYYY-MM-DD HH:mm'),
    },
    {
      title: t('list.table.actions'),
      key: 'action',
      width: 150,
      render: (_: any, record: Recipient) => {
        const actions: ActionItem[] = [
          {
            key: 'edit',
            icon: <EditOutlined />,
            label: t('list.table.edit'),
            onClick: () => navigate(`/recipients/edit/${record.id}`),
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
        onAction={() => navigate('/recipients/create')}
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

      {/* Table Card */}
      <Card>
        <Table
          columns={columns}
          dataSource={recipients}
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

export default RecipientList;
