import React, { useEffect, useState } from 'react';
import { Table, Button, Space, message, Popconfirm, Empty, Tag, Card, Form, Input, Select, Typography, Tooltip } from 'antd';
import { EditOutlined, DeleteOutlined, CopyOutlined, PlusOutlined, SearchOutlined, ReloadOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import dayjs from 'dayjs';
import StatusTag from '../../components/common/StatusTag';
import { scriptApi } from '../../api/script';
import { SQLScript } from '../../types/script';

const { Title, Text } = Typography;

const ScriptList: React.FC = () => {
  const navigate = useNavigate();
  const { t } = useTranslation('script');
  const { t: tc } = useTranslation('common');
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [scripts, setScripts] = useState<SQLScript[]>([]);
  const [total, setTotal] = useState(0);
  const [pagination, setPagination] = useState({ page: 1, page_size: 10 });
  const [filters, setFilters] = useState<any>({});

  useEffect(() => {
    loadData();
  }, [pagination, filters]);

  const loadData = async () => {
    setLoading(true);
    try {
      const response = await scriptApi.list({ ...pagination, ...filters }) as any;
      setScripts(response.items || []);
      setTotal(response.total || 0);
    } catch (error) {
      console.error('Failed to load scripts:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await scriptApi.delete(id);
      message.success(t('list.deleteSuccess'));
      loadData();
    } catch (error) {
      console.error('Failed to delete script:', error);
    }
  };

  const handleCopy = async (scriptId: number) => {
    try {
      console.log('Copying script:', scriptId);
      message.success(t('list.copySuccess'));
      loadData();
    } catch (error) {
      console.error('Failed to copy script:', error);
    }
  };

  const handleSearch = (values: any) => {
    setFilters(values);
    setPagination({ ...pagination, page: 1 });
  };

  const handleReset = () => {
    form.resetFields();
    setFilters({});
    setPagination({ ...pagination, page: 1 });
  };

  const columns = [
    {
      title: t('list.table.scriptInfo'),
      key: 'info',
      render: (_: any, record: SQLScript) => {
        const paramCount = record.parameters?.length || 0;
        return (
          <div>
            <div style={{ fontWeight: 500, color: '#262626', marginBottom: 4 }}>
              {record.name}
            </div>
            <div style={{ fontSize: 12, color: '#8c8c8c' }}>
              {record.datasource_name || t('list.table.noDatasource')} · {t('list.table.paramCount')}
              <Tag color="blue" style={{ marginLeft: 4 }}>{paramCount}</Tag>
            </div>
          </div>
        );
      },
    },
    {
      title: t('list.table.status'),
      key: 'status',
      width: 100,
      render: (_: any, record: SQLScript) => (
        <StatusTag status={record.is_active ? 'active' : 'inactive'} />
      ),
    },
    {
      title: t('list.table.createdAt'),
      dataIndex: 'created_at',
      key: 'created_at',
      width: 150,
      render: (text: string) => dayjs(text).format('YYYY-MM-DD HH:mm'),
    },
    {
      title: t('list.table.actions'),
      key: 'action',
      width: 180,
      render: (_: any, record: SQLScript) => (
        <Space size={4}>
          <Tooltip
            title={t('list.table.edit')}
            color="#fff"
            overlayInnerStyle={{ color: 'rgba(0, 0, 0, 0.88)' }}
          >
            <Button
              type="text"
              size="small"
              shape="circle"
              icon={<EditOutlined />}
              style={{ color: '#1890ff' }}
              onClick={() => navigate(`/scripts/edit/${record.id}`)}
            />
          </Tooltip>

          <Tooltip
            title={t('list.table.copy')}
            color="#fff"
            overlayInnerStyle={{ color: 'rgba(0, 0, 0, 0.88)' }}
          >
            <Button
              type="text"
              size="small"
              shape="circle"
              icon={<CopyOutlined />}
              style={{ color: '#1890ff' }}
              onClick={() => handleCopy(record.id)}
            />
          </Tooltip>

          <Popconfirm
            title={t('list.deleteConfirm')}
            onConfirm={() => handleDelete(record.id)}
            okText={tc('buttons.confirm')}
            cancelText={tc('buttons.cancel')}
          >
            <Tooltip
              title={t('list.table.delete')}
              color="#fff"
              overlayInnerStyle={{ color: 'rgba(0, 0, 0, 0.88)' }}
            >
              <Button
                type="text"
                size="small"
                shape="circle"
                danger
                icon={<DeleteOutlined />}
              />
            </Tooltip>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <div style={{ padding: 24 }}>
      {/* Page Header */}
      <div style={{ marginBottom: 24, display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <Title level={4} style={{ marginBottom: 8, marginTop: 0 }}>{t('list.title')}</Title>
          <Text type="secondary">{t('list.description')}</Text>
        </div>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => navigate('/scripts/create')}>
          {t('list.createButton')}
        </Button>
      </div>

      {/* Filter Card */}
      <Card style={{ marginBottom: 24 }}>
        <Form form={form} layout="inline" onFinish={handleSearch}>
          <Form.Item name="search" label={t('list.filter.name')}>
            <Input placeholder={t('list.filter.namePlaceholder')} style={{ width: 200 }} allowClear />
          </Form.Item>
          <Form.Item name="status" label={t('list.filter.status')}>
            <Select placeholder={tc('placeholder.pleaseSelect', { field: t('list.filter.status') })} style={{ width: 150 }} allowClear>
              <Select.Option value="active">{tc('status.active')}</Select.Option>
              <Select.Option value="draft">{tc('status.draft')}</Select.Option>
              <Select.Option value="disabled">{tc('status.disabled')}</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item>
            <Space>
              <Button type="primary" icon={<SearchOutlined />} htmlType="submit">{tc('buttons.search')}</Button>
              <Button icon={<ReloadOutlined />} onClick={handleReset}>{tc('buttons.reset')}</Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>

      {/* Table Card */}
      <Card>
        <Table
          columns={columns}
          dataSource={scripts}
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

export default ScriptList;
