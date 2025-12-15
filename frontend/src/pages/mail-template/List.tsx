import React, { useEffect, useState } from 'react';
import { Card, Table, message } from 'antd';
import { EditOutlined, DeleteOutlined } from '@ant-design/icons';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import dayjs from 'dayjs';
import PageHeader from '../../components/common/PageHeader';
import FilterBar from '../../components/common/FilterBar';
import StatusTag from '../../components/common/StatusTag';
import RowActions, { ActionItem } from '../../components/common/RowActions';
import { mailTemplateApi } from '../../api/mailTemplate';
import { MailTemplate } from '../../types/mailTemplate';

const MailTemplateList: React.FC = () => {
  const { t } = useTranslation('mailTemplate');
  const { t: tc } = useTranslation('common');
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [templates, setTemplates] = useState<MailTemplate[]>([]);
  const [total, setTotal] = useState(0);
  const [pagination, setPagination] = useState({ page: 1, page_size: 10 });
  const [filters, setFilters] = useState<{ search?: string; is_active?: string }>({});

  useEffect(() => {
    loadData();
  }, [pagination, filters]);

  const loadData = async () => {
    setLoading(true);
    try {
      // Convert string filter value to boolean for API
      let isActiveFilter: boolean | undefined;
      if (filters.is_active === 'active') {
        isActiveFilter = true;
      } else if (filters.is_active === 'inactive') {
        isActiveFilter = false;
      }

      const response: any = await mailTemplateApi.list({
        ...pagination,
        search: filters.search,
        is_active: isActiveFilter,
      });
      setTemplates(response.items || []);
      setTotal(response.total || 0);
    } catch (error) {
      console.error('Failed to load mail templates:', error);
      message.error(t('list.loadFailed'));
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await mailTemplateApi.delete(id);
      message.success(t('list.deleteSuccess'));
      loadData();
    } catch (error) {
      console.error('Failed to delete mail template:', error);
      message.error(t('list.deleteFailed'));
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
      name: 'is_active',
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
      title: t('list.table.name'),
      dataIndex: 'name',
      key: 'name',
      render: (text: string) => <span style={{ fontWeight: 500 }}>{text}</span>,
    },
    {
      title: t('list.table.description'),
      dataIndex: 'description',
      key: 'description',
      ellipsis: true,
      render: (text: string) => text || '-',
    },
    {
      title: t('list.table.subject'),
      dataIndex: 'subject_template',
      key: 'subject_template',
      ellipsis: true,
    },
    {
      title: t('list.table.status'),
      dataIndex: 'is_active',
      key: 'is_active',
      width: 120,
      render: (value: boolean) => <StatusTag status={value ? 'active' : 'inactive'} />,
    },
    {
      title: t('list.table.updatedAt'),
      dataIndex: 'updated_at',
      key: 'updated_at',
      width: 180,
      render: (text: string) => dayjs(text).format('YYYY-MM-DD HH:mm'),
    },
    {
      title: t('list.table.actions'),
      key: 'actions',
      width: 160,
      fixed: 'right' as const,
      render: (_: any, record: MailTemplate) => {
        const actions: ActionItem[] = [
          {
            key: 'edit',
            icon: <EditOutlined />,
            label: t('list.table.edit'),
            onClick: () => navigate(`/mail-templates/edit/${record.id}`),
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
        onAction={() => navigate('/mail-templates/create')}
      />

      <FilterBar filters={filterItems} onSearch={handleSearch} onReset={handleReset} />

      <Card>
        <Table
          rowKey="id"
          loading={loading}
          columns={columns}
          dataSource={templates}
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
    </div>
  );
};

export default MailTemplateList;
