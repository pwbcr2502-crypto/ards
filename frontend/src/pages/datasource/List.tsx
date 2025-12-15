import React, { useEffect, useState } from 'react';
import { Table, message, Empty, Card, Tooltip } from 'antd';
import { EditOutlined, DeleteOutlined, ThunderboltOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import dayjs from 'dayjs';
import PageHeader from '../../components/common/PageHeader';
import FilterBar from '../../components/common/FilterBar';
import StatusTag from '../../components/common/StatusTag';
import TypeTag from '../../components/common/TypeTag';
import RowActions, { ActionItem } from '../../components/common/RowActions';
import { datasourceApi } from '../../api/datasource';
import { DataSource } from '../../types/datasource';

const DataSourceList: React.FC = () => {
  const navigate = useNavigate();
  const { t } = useTranslation('datasource');
  const { t: tc } = useTranslation('common');
  const [loading, setLoading] = useState(false);
  const [datasources, setDatasources] = useState<DataSource[]>([]);
  const [total, setTotal] = useState(0);
  const [pagination, setPagination] = useState({ page: 1, page_size: 10 });
  const [filters, setFilters] = useState<any>({});

  useEffect(() => {
    loadData();
  }, [pagination, filters]);

  const loadData = async () => {
    setLoading(true);
    try {
      const response = await datasourceApi.list({ ...pagination, ...filters }) as any;
      const items = (response.items || []).map((item: any) => ({
        ...item,
        status:
          item.status === 'active'
            ? 'active'
            : item.status === 'inactive'
              ? 'inactive'
              : item.is_active
                ? 'active'
                : 'inactive',
      }));
      setDatasources(items);
      setTotal(response.total || 0);
    } catch (error) {
      console.error('Failed to load datasources:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await datasourceApi.delete(id);
      message.success(t('list.deleteSuccess'));
      loadData();
    } catch (error) {
      console.error('Failed to delete datasource:', error);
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
      label: t('list.filter.name'),
      type: 'input' as const,
      placeholder: t('list.filter.namePlaceholder'),
    },
    {
      name: 'status',
      label: t('list.filter.status'),
      type: 'select' as const,
      options: [
        { label: tc('status.active'), value: 'active' },
        { label: tc('status.inactive'), value: 'inactive' },
      ],
    },
  ];

  const columns = [
    {
      title: t('list.table.datasource'),
      key: 'info',
      render: (_: any, record: DataSource) => (
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
            <span className="cell-primary">{record.name}</span>
            <TypeTag type={record.type} category="database" />
          </div>
          <div className="cell-secondary">
            {record.host}:{record.port} / {record.database}
          </div>
        </div>
      ),
    },
    {
      title: t('list.table.connectionStatus'),
      dataIndex: 'connection_status',
      key: 'connection_status',
      width: 100,
      align: 'center' as const,
      render: (status: string) => {
        if (status === 'available') {
          return (
            <Tooltip title={t('list.table.connectionAvailable')}>
              <ThunderboltOutlined style={{ color: '#52c41a', fontSize: 18 }} />
            </Tooltip>
          );
        } else if (status === 'unavailable') {
          return (
            <Tooltip title={t('list.table.connectionUnavailable')}>
              <ThunderboltOutlined style={{ color: '#ff4d4f', fontSize: 18 }} />
            </Tooltip>
          );
        }
        return (
          <Tooltip title={t('list.table.notTested')}>
            <ThunderboltOutlined style={{ color: '#d9d9d9', fontSize: 18 }} />
          </Tooltip>
        );
      },
    },
    {
      title: t('list.table.status'),
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status: DataSource['status']) => <StatusTag status={status || 'inactive'} />,
    },
    {
      title: t('list.table.createdAt'),
      dataIndex: 'created_at',
      key: 'created_at',
      width: 150,
      align: 'right' as const,
      render: (text: string) => dayjs(text).format('YYYY-MM-DD HH:mm'),
    },
    {
      title: t('list.table.actions'),
      key: 'action',
      width: 150,
      render: (_: any, record: DataSource) => {
        const actions: ActionItem[] = [
          {
            key: 'edit',
            icon: <EditOutlined />,
            label: t('list.table.edit'),
            onClick: () => navigate(`/datasources/edit/${record.id}`),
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
    <div className="page-container">
      <PageHeader
        title={t('list.title')}
        description={t('list.description')}
        actionText={t('list.createButton')}
        onAction={() => navigate('/datasources/create')}
      />

      <FilterBar filters={filterItems} onSearch={handleSearch} onReset={handleReset} />

      <Card>
        <Table
          columns={columns}
          dataSource={datasources}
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

export default DataSourceList;
