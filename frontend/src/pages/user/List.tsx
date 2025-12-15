import React, { useEffect, useState } from 'react';
import { Table, message, Card, Switch, Tag } from 'antd';
import { EditOutlined, DeleteOutlined, KeyOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import dayjs from 'dayjs';
import PageHeader from '../../components/common/PageHeader';
import FilterBar from '../../components/common/FilterBar';
import StatusTag from '../../components/common/StatusTag';
import RowActions, { ActionItem } from '../../components/common/RowActions';
import { userApi, roleApi } from '../../api/user';
import { UserDetail, Role } from '../../types/user';
import ResetPasswordModal from './ResetPasswordModal';

const UserList: React.FC = () => {
  const navigate = useNavigate();
  const { t } = useTranslation('user');
  const { t: tc } = useTranslation('common');
  const [loading, setLoading] = useState(false);
  const [users, setUsers] = useState<UserDetail[]>([]);
  const [roles, setRoles] = useState<Role[]>([]);
  const [total, setTotal] = useState(0);
  const [pagination, setPagination] = useState({ page: 1, page_size: 10 });
  const [filters, setFilters] = useState<any>({});
  const [resetPasswordModalVisible, setResetPasswordModalVisible] = useState(false);
  const [selectedUserId, setSelectedUserId] = useState<number | null>(null);

  useEffect(() => {
    loadRoles();
  }, []);

  useEffect(() => {
    loadData();
  }, [pagination, filters]);

  const loadRoles = async () => {
    try {
      const response = await roleApi.list();
      setRoles(response || []);
    } catch (error) {
      console.error('Failed to load roles:', error);
    }
  };

  const loadData = async () => {
    setLoading(true);
    try {
      const response = await userApi.list({ ...pagination, ...filters }) as any;
      setUsers(response.items || []);
      setTotal(response.total || 0);
    } catch (error) {
      console.error('Failed to load users:', error);
      message.error(t('list.loadFailed'));
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await userApi.delete(id);
      message.success(t('list.deleteSuccess'));
      loadData();
    } catch (error) {
      console.error('Failed to delete user:', error);
      message.error(t('list.deleteFailed'));
    }
  };

  const handleStatusToggle = async (id: number, currentStatus: boolean) => {
    try {
      if (currentStatus) {
        await userApi.disable(id);
        message.success(t('list.disableSuccess'));
      } else {
        await userApi.enable(id);
        message.success(t('list.enableSuccess'));
      }
      loadData();
    } catch (error) {
      console.error('Failed to toggle status:', error);
      message.error(t('list.statusToggleFailed'));
    }
  };

  const handleResetPassword = (id: number) => {
    setSelectedUserId(id);
    setResetPasswordModalVisible(true);
  };

  const handleResetPasswordSuccess = () => {
    setResetPasswordModalVisible(false);
    setSelectedUserId(null);
    message.success(t('resetPassword.success'));
  };

  const handleSearch = (values: any) => {
    setFilters(values);
    setPagination({ ...pagination, page: 1 });
  };

  const handleReset = () => {
    setFilters({});
    setPagination({ ...pagination, page: 1 });
  };

  const getRoleColor = (roleName: string) => {
    const colorMap: Record<string, string> = {
      admin: 'red',
      reviewer: 'orange',
      operator: 'blue',
      executor: 'green',
    };
    return colorMap[roleName] || 'default';
  };

  const filterItems = [
    {
      name: 'search',
      label: t('list.filter.search'),
      type: 'input' as const,
      placeholder: t('list.filter.searchPlaceholder'),
    },
    {
      name: 'status',
      label: t('list.filter.status'),
      type: 'select' as const,
      options: [
        { label: tc('status.active'), value: 'true' },
        { label: tc('status.inactive'), value: 'false' },
      ],
    },
    {
      name: 'role_id',
      label: t('list.filter.role'),
      type: 'select' as const,
      options: roles.map(role => ({ label: tc(`role.${role.name}`), value: role.id })),
    },
  ];

  const columns = [
    {
      title: t('list.table.username'),
      dataIndex: 'username',
      key: 'username',
      width: 150,
      render: (text: string) => <span style={{ fontWeight: 500 }}>{text}</span>,
    },
    {
      title: t('list.table.fullName'),
      dataIndex: 'full_name',
      key: 'full_name',
      width: 150,
      render: (text: string) => text || '-',
    },
    {
      title: t('list.table.email'),
      dataIndex: 'email',
      key: 'email',
      width: 200,
      render: (text: string) => text || '-',
    },
    {
      title: t('list.table.roles'),
      dataIndex: 'roles',
      key: 'roles',
      width: 200,
      render: (roles: Role[]) => (
        <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap' }}>
          {roles.map(role => (
            <Tag key={role.id} color={getRoleColor(role.name)}>
              {tc(`role.${role.name}`)}
            </Tag>
          ))}
        </div>
      ),
    },
    {
      title: t('list.table.status'),
      dataIndex: 'is_active',
      key: 'is_active',
      width: 100,
      render: (isActive: boolean) => <StatusTag status={isActive ? 'active' : 'inactive'} />,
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
      width: 180,
      fixed: 'right' as const,
      render: (_: any, record: UserDetail) => {
        const actions: ActionItem[] = [
          {
            key: 'edit',
            icon: <EditOutlined />,
            label: t('list.table.edit'),
            onClick: () => navigate(`/users/edit/${record.id}`),
          },
          {
            key: 'reset_password',
            icon: <KeyOutlined />,
            label: t('list.table.resetPassword'),
            onClick: () => handleResetPassword(record.id),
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

        return (
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <Switch
              size="small"
              checked={record.is_active}
              onChange={() => handleStatusToggle(record.id, record.is_active)}
            />
            <RowActions actions={actions} />
          </div>
        );
      },
    },
  ];

  return (
    <div className="page-container">
      <PageHeader
        title={t('list.title')}
        description={t('list.description')}
        actionText={t('list.createButton')}
        onAction={() => navigate('/users/create')}
      />

      <FilterBar filters={filterItems} onSearch={handleSearch} onReset={handleReset} />

      <Card>
        <Table
          columns={columns}
          dataSource={users}
          rowKey="id"
          loading={loading}
          size="middle"
          scroll={{ x: 1200 }}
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

      {/* Reset Password Modal */}
      {resetPasswordModalVisible && selectedUserId && (
        <ResetPasswordModal
          visible={resetPasswordModalVisible}
          userId={selectedUserId}
          onSuccess={handleResetPasswordSuccess}
          onCancel={() => {
            setResetPasswordModalVisible(false);
            setSelectedUserId(null);
          }}
        />
      )}
    </div>
  );
};

export default UserList;
