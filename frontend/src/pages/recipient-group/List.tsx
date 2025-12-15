import React, { useEffect, useState } from 'react';
import { Table, message, Tag, Card, Empty } from 'antd';
import { EditOutlined, DeleteOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import dayjs from 'dayjs';
import PageHeader from '../../components/common/PageHeader';
import FilterBar from '../../components/common/FilterBar';
import StatusTag from '../../components/common/StatusTag';
import RowActions, { ActionItem } from '../../components/common/RowActions';
import { recipientGroupApi } from '../../api/recipient';
import { RecipientGroup } from '../../types/recipient';

const RecipientGroupList: React.FC = () => {
  const navigate = useNavigate();
  const { t } = useTranslation('recipient');
  const { t: tc } = useTranslation('common');
  const [loading, setLoading] = useState(false);
  const [groups, setGroups] = useState<RecipientGroup[]>([]);
  const [total, setTotal] = useState(0);
  const [pagination, setPagination] = useState({ page: 1, page_size: 10 });
  const [filters, setFilters] = useState<any>({});

  useEffect(() => {
    loadData();
  }, [pagination, filters]);

  const loadData = async () => {
    setLoading(true);
    try {
      const response = await recipientGroupApi.list({ ...pagination, ...filters }) as any;
      setGroups(response.items || []);
      setTotal(response.total || 0);
    } catch (error) {
      console.error('Failed to load recipient groups:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await recipientGroupApi.delete(id);
      message.success(t('group.deleteSuccess'));
      loadData();
    } catch (error) {
      console.error('Failed to delete recipient group:', error);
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

  const filterItems = [
    {
      name: 'search',
      label: t('group.filter.name'),
      type: 'input' as const,
      placeholder: t('group.filter.namePlaceholder'),
    },
    {
      name: 'status',
      label: t('group.filter.status'),
      type: 'select' as const,
      options: [
        { label: tc('status.active'), value: 'active' },
        { label: tc('status.inactive'), value: 'inactive' },
      ],
    },
    {
      name: 'usage',
      label: t('group.filter.usage'),
      type: 'select' as const,
      options: [
        { label: t('group.usage.to'), value: 'to' },
        { label: t('group.usage.cc'), value: 'cc' },
        { label: t('group.usage.both'), value: 'both' },
      ],
    },
  ];

  const renderUsageTag = (usage: RecipientGroup['default_usage']) => {
    if (usage === 'cc') return <Tag color="volcano">{t('group.usage.cc')}</Tag>;
    if (usage === 'both') return <Tag color="green">{t('group.usage.both')}</Tag>;
    return <Tag color="blue">{t('group.usage.to')}</Tag>;
  };

  const columns = [
    {
      title: t('group.table.name'),
      dataIndex: 'name',
      key: 'name',
      render: (text: string) => <span className="cell-primary">{text}</span>,
    },
    {
      title: t('group.table.usage'),
      dataIndex: 'default_usage',
      key: 'default_usage',
      width: 120,
      render: (usage: RecipientGroup['default_usage']) => renderUsageTag(usage || 'to'),
    },
    {
      title: tc('common.description'),
      dataIndex: 'description',
      key: 'description',
    },
    {
      title: t('group.table.memberCount'),
      dataIndex: 'recipients',
      key: 'recipient_count',
      width: 120,
      align: 'center' as const,
      render: (recipients: any[]) => (
        <Tag color="blue">{recipients?.length || 0}</Tag>
      ),
    },
    {
      title: tc('common.status'),
      dataIndex: 'is_active',
      key: 'is_active',
      width: 100,
      render: (_: any, record: RecipientGroup) => <StatusTag status={(record.is_active ?? true) ? 'active' : 'inactive'} />,
    },
    {
      title: t('group.table.createdAt'),
      dataIndex: 'created_at',
      key: 'created_at',
      width: 170,
      align: 'right' as const,
      render: (text: string) => dayjs(text).format('YYYY-MM-DD HH:mm'),
    },
    {
      title: t('group.table.actions'),
      key: 'action',
      width: 150,
      render: (_: any, record: RecipientGroup) => {
        const actions: ActionItem[] = [
          {
            key: 'edit',
            icon: <EditOutlined />,
            label: t('group.table.edit'),
            onClick: () => navigate(`/recipient-groups/edit/${record.id}`),
          },
          {
            key: 'delete',
            icon: <DeleteOutlined />,
            label: t('group.table.delete'),
            danger: true,
            confirm: true,
            confirmTitle: t('group.deleteConfirm'),
            onClick: () => handleDelete(record.id),
          },
        ];
        return <RowActions actions={actions} />;
      },
    },
  ];

  return (
    <div className="page-container">
      <PageHeader
        title={t('group.listTitle')}
        description={t('group.listDescription')}
        actionText={t('group.createButton')}
        onAction={() => navigate('/recipient-groups/create')}
      />

      <FilterBar filters={filterItems} onSearch={handleSearch} onReset={handleReset} />

      <Card>
        <Table
          columns={columns}
          dataSource={groups}
          rowKey="id"
          loading={loading}
          size="middle"
          locale={{
            emptyText: <Empty description={t('group.listDescription')} />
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

export default RecipientGroupList;
