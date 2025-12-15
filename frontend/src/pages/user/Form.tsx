import React, { useState, useEffect } from 'react';
import { Form, Input, Button, Card, Space, Typography, message, Select, Checkbox } from 'antd';
import { useNavigate, useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { userApi, roleApi } from '../../api/user';
import { Role } from '../../types/user';

const { Title, Text } = Typography;

const UserForm: React.FC = () => {
  const { t } = useTranslation(['user', 'common']);
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [roles, setRoles] = useState<Role[]>([]);
  const isEdit = !!id;

  useEffect(() => {
    loadRoles();
    if (isEdit) {
      loadUser();
    }
  }, [id]);

  const loadRoles = async () => {
    try {
      const response = await roleApi.list();
      setRoles(response || []);
    } catch (error) {
      console.error('Failed to load roles:', error);
      message.error(t('form.loadRolesFailed'));
    }
  };

  const loadUser = async () => {
    try {
      const response = await userApi.get(Number(id)) as any;
      // Transform roles array to role_ids array for form
      const formData = {
        ...response,
        role_ids: response.roles?.map((r: Role) => r.id) || [],
        status: response.is_active ? 'active' : 'inactive'
      };
      form.setFieldsValue(formData);
    } catch (error) {
      console.error('Failed to load user:', error);
      message.error(t('form.loadFailed'));
    }
  };

  const handleSubmit = async (values: any) => {
    setLoading(true);
    try {
      // Transform status to is_active for backend
      const submitData = {
        username: values.username,
        email: values.email || undefined,
        full_name: values.full_name || undefined,
        role_ids: values.role_ids || [],
      };

      if (isEdit) {
        // Edit mode - include is_active
        await userApi.update(Number(id), {
          ...submitData,
          is_active: values.status === 'active'
        });
        message.success(t('form.updateSuccess'));
      } else {
        // Create mode - include password and is_active defaults to true
        await userApi.create({
          ...submitData,
          password: values.password,
          is_active: true,
        });
        message.success(t('form.createSuccess'));
      }
      navigate('/users');
    } catch (error: any) {
      console.error('Failed to save user:', error);
      const errorMsg = error?.response?.data?.message || t('form.saveFailed');
      message.error(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: 24 }}>
      {/* Page Header */}
      <div style={{ marginBottom: 24 }}>
        <Title level={4} style={{ marginBottom: 8, marginTop: 0 }}>
          {isEdit ? t('form.editTitle') : t('form.createTitle')}
        </Title>
        <Text type="secondary">
          {isEdit ? t('form.editDescription') : t('form.createDescription')}
        </Text>
      </div>

      <Card style={{ maxWidth: 800 }}>
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          initialValues={{ status: 'active', role_ids: [] }}
          autoComplete="off"
        >
          <Form.Item
            name="username"
            label={t('form.fields.username')}
            rules={[
              { required: true, message: t('form.fields.usernameRequired') },
              { min: 3, message: t('form.fields.usernameMinLength') },
              { max: 50, message: t('form.fields.usernameMaxLength') }
            ]}
          >
            <Input
              placeholder={t('form.fields.usernamePlaceholder')}
              disabled={isEdit}
              autoComplete="off"
            />
          </Form.Item>

          {!isEdit && (
            <Form.Item
              name="password"
              label={t('form.fields.password')}
              rules={[
                { required: true, message: t('form.fields.passwordRequired') },
                { min: 6, message: t('form.fields.passwordMinLength') }
              ]}
            >
              <Input.Password placeholder={t('form.fields.passwordPlaceholder')} autoComplete="new-password" />
            </Form.Item>
          )}

          {!isEdit && (
            <Form.Item
              name="confirm_password"
              label={t('form.fields.confirmPassword')}
              dependencies={['password']}
              rules={[
                { required: true, message: t('form.fields.confirmPasswordRequired') },
                ({ getFieldValue }) => ({
                  validator(_, value) {
                    if (!value || getFieldValue('password') === value) {
                      return Promise.resolve();
                    }
                    return Promise.reject(new Error(t('form.fields.passwordMismatch')));
                  },
                }),
              ]}
            >
              <Input.Password placeholder={t('form.fields.confirmPasswordPlaceholder')} autoComplete="new-password" />
            </Form.Item>
          )}

          <Form.Item
            name="email"
            label={t('form.fields.email')}
            rules={[
              { type: 'email', message: t('form.fields.emailInvalid') }
            ]}
          >
            <Input placeholder={t('form.fields.emailPlaceholder')} />
          </Form.Item>

          <Form.Item
            name="full_name"
            label={t('form.fields.fullName')}
          >
            <Input placeholder={t('form.fields.fullNamePlaceholder')} />
          </Form.Item>

          <Form.Item
            name="role_ids"
            label={t('form.fields.roles')}
            rules={[{ required: true, message: t('form.fields.rolesRequired') }]}
          >
            <Checkbox.Group style={{ width: '100%' }}>
              <Space direction="vertical">
                {roles.map(role => (
                  <Checkbox key={role.id} value={role.id}>
                    {t(`common:role.${role.name}`)} - {role.description}
                  </Checkbox>
                ))}
              </Space>
            </Checkbox.Group>
          </Form.Item>

          {isEdit && (
            <Form.Item
              name="status"
              label={t('form.fields.status')}
              rules={[{ required: true }]}
            >
              <Select
                options={[
                  { label: t('common:status.active'), value: 'active' },
                  { label: t('common:status.inactive'), value: 'inactive' },
                ]}
              />
            </Form.Item>
          )}

          <Form.Item>
            <Space>
              <Button type="primary" htmlType="submit" loading={loading}>
                {isEdit ? t('common:buttons.update') : t('common:buttons.create')}
              </Button>
              <Button onClick={() => navigate('/users')}>
                {t('common:buttons.cancel')}
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
};

export default UserForm;
