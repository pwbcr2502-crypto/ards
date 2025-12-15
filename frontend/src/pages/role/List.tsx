import React, { useEffect, useState } from 'react';
import { Table, message, Card, Tag, Modal, Form, Input } from 'antd';
import { EditOutlined, SettingOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import dayjs from 'dayjs';
import PageHeader from '../../components/common/PageHeader';
import RowActions, { ActionItem } from '../../components/common/RowActions';
import { roleApi } from '../../api/user';
import { Role } from '../../types/user';


const RoleList: React.FC = () => {
  const navigate = useNavigate();
  const { t } = useTranslation('user');
  const { t: tc } = useTranslation('common');
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [roles, setRoles] = useState<Role[]>([]);
  const [editModalVisible, setEditModalVisible] = useState(false);
  const [editingRole, setEditingRole] = useState<Role | null>(null);
  const [submitLoading, setSubmitLoading] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const response = await roleApi.list() as any;
      setRoles(Array.isArray(response) ? response : (response.data || []));
    } catch (error) {
      console.error('Failed to load roles:', error);
      message.error(t('role.list.loadFailed'));
    } finally {
      setLoading(false);
    }
  };

  const handleEditDescription = (role: Role) => {
    setEditingRole(role);
    form.setFieldsValue({ description: role.description });
    setEditModalVisible(true);
  };

  const handleSaveDescription = async () => {
    try {
      const values = await form.validateFields();
      setSubmitLoading(true);

      if (editingRole) {
        await roleApi.update(editingRole.id, { description: values.description });
        message.success(t('role.list.updateSuccess'));
        setEditModalVisible(false);
        setEditingRole(null);
        form.resetFields();
        loadData();
      }
    } catch (error: any) {
      console.error('Failed to update role:', error);
      if (error.errorFields) {
        return;
      }
      const errorMsg = error?.response?.data?.message || t('role.list.updateFailed');
      message.error(errorMsg);
    } finally {
      setSubmitLoading(false);
    }
  };

  const handleCancelEdit = () => {
    setEditModalVisible(false);
    setEditingRole(null);
    form.resetFields();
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

  const columns = [
    {
      title: t('role.list.table.name'),
      dataIndex: 'name',
      key: 'name',
      width: 150,
      render: (name: string) => (
        <Tag color={getRoleColor(name)}>
          {tc(`role.${name}`)}
        </Tag>
      ),
    },
    {
      title: t('role.list.table.description'),
      dataIndex: 'description',
      key: 'description',
      render: (text: string) => text || '-',
    },
    {
      title: t('role.list.table.userCount'),
      dataIndex: 'user_count',
      key: 'user_count',
      width: 120,
      render: (count: number) => count || 0,
    },
    {
      title: t('role.list.table.menuCount'),
      dataIndex: 'menus',
      key: 'menus',
      width: 120,
      render: (menus: string[]) => menus?.length || 0,
    },
    {
      title: t('role.list.table.updatedAt'),
      dataIndex: 'updated_at',
      key: 'updated_at',
      width: 170,
      render: (text: string) => dayjs(text).format('YYYY-MM-DD HH:mm'),
    },
    {
      title: t('role.list.table.actions'),
      key: 'action',
      width: 250,
      render: (_: any, record: Role) => {
        const actions: ActionItem[] = [
          {
            key: 'edit',
            icon: <EditOutlined />,
            label: t('role.list.table.editDescription'),
            onClick: () => handleEditDescription(record),
          },
          {
            key: 'permissions',
            icon: <SettingOutlined />,
            label: t('role.list.table.configurePermissions'),
            onClick: () => navigate(`/roles/${record.id}/menus`),
          },
        ];
        return <RowActions actions={actions} />;
      },
    },
  ];

  return (
    <div style={{ padding: 24 }}>
      {/* Page Header */}
      <PageHeader
        title={t('role.list.title')}
        description={t('role.list.description')}
      />

      {/* Table Card */}
      <Card>
        <Table
          columns={columns}
          dataSource={roles}
          rowKey="id"
          loading={loading}
          size="middle"
          pagination={false}
        />
      </Card>

      {/* Edit Description Modal */}
      <Modal
        title={t('role.list.editModal.title')}
        open={editModalVisible}
        onOk={handleSaveDescription}
        onCancel={handleCancelEdit}
        confirmLoading={submitLoading}
        okText={tc('buttons.save')}
        cancelText={tc('buttons.cancel')}
      >
        <Form
          form={form}
          layout="vertical"
          style={{ marginTop: 24 }}
        >
          <Form.Item
            name="description"
            label={t('role.list.editModal.description')}
            rules={[
              { required: true, message: t('role.list.editModal.descriptionRequired') }
            ]}
          >
            <Input.TextArea
              rows={4}
              placeholder={t('role.list.editModal.descriptionPlaceholder')}
            />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default RoleList;
