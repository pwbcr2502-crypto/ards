import React, { useState, useEffect } from 'react';
import { Form, Input, Button, Card, Space, Typography, message, Select } from 'antd';
import { useNavigate, useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { recipientApi } from '../../api/recipient';
// Types removed - using 'any' for form values transformation

const { Title, Text } = Typography;

const RecipientForm: React.FC = () => {
  const { t } = useTranslation(['recipient', 'common']);
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const isEdit = !!id;

  useEffect(() => {
    if (isEdit) {
      loadRecipient();
    }
  }, [id]);

  const loadRecipient = async () => {
    try {
      const response = await recipientApi.get(Number(id)) as any;
      // Transform is_active to status for form
      const formData = {
        ...response,
        status: response.is_active ? 'active' : 'inactive'
      };
      form.setFieldsValue(formData);
    } catch (error) {
      console.error('Failed to load recipient:', error);
      message.error(t('form.loadFailed'));
    }
  };

  const handleSubmit = async (values: any) => {
    setLoading(true);
    try {
      // Transform status to is_active for backend
      const submitData = {
        ...values,
        is_active: values.status === 'active'
      };
      delete submitData.status;

      if (isEdit) {
        await recipientApi.update(Number(id), submitData);
        message.success(t('form.updateSuccess'));
      } else {
        await recipientApi.create(submitData);
        message.success(t('form.createSuccess'));
      }
      navigate('/recipients');
    } catch (error) {
      console.error('Failed to save recipient:', error);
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
          initialValues={{ status: 'active' }}
        >
          <Form.Item
            name="name"
            label={t('form.fields.name')}
            rules={[{ required: true, message: t('form.fields.nameRequired') }]}
          >
            <Input placeholder={t('form.fields.namePlaceholder')} />
          </Form.Item>

          <Form.Item
            name="email"
            label={t('form.fields.email')}
            rules={[
              { required: true, message: t('form.fields.emailRequired') },
              { type: 'email', message: t('form.fields.emailInvalid') }
            ]}
          >
            <Input placeholder={t('form.fields.emailPlaceholder')} />
          </Form.Item>

          <Form.Item
            name="department"
            label={t('form.fields.department')}
          >
            <Input placeholder={t('form.fields.departmentPlaceholder')} />
          </Form.Item>

          <Form.Item
            name="phone"
            label={t('form.fields.phone')}
          >
            <Input placeholder={t('form.fields.phonePlaceholder')} />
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
              <Button onClick={() => navigate('/recipients')}>
                {t('form.buttons.cancel')}
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
};

export default RecipientForm;
