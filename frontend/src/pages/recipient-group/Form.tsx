import React, { useState, useEffect } from 'react';
import { Form, Input, Button, Card, Space, Typography, message, Select } from 'antd';
import { useNavigate, useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { recipientGroupApi, recipientApi } from '../../api/recipient';
import { Recipient } from '../../types/recipient';

const { Title, Text } = Typography;
const { TextArea } = Input;

const RecipientGroupForm: React.FC = () => {
  const { t } = useTranslation(['recipient', 'common']);
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [recipients, setRecipients] = useState<Recipient[]>([]);
  const isEdit = !!id;

  useEffect(() => {
    loadRecipients();
    if (isEdit) {
      loadRecipientGroup();
    }
  }, [id]);

  const loadRecipients = async () => {
    try {
      const response = await recipientApi.list({ page: 1, page_size: 1000, status: 'active' }) as any;
      setRecipients(response.items || []);
    } catch (error) {
      console.error('Failed to load recipients:', error);
    }
  };

  const loadRecipientGroup = async () => {
    try {
      const response = await recipientGroupApi.get(Number(id)) as any;
      // Transform recipients array to recipient_ids for form
      const formData = {
        ...response,
        recipient_ids: response.recipients?.map((r: any) => r.id) || [],
        status: response.is_active ? 'active' : 'inactive'
      };
      form.setFieldsValue(formData);
    } catch (error) {
      console.error('Failed to load recipient group:', error);
      message.error(t('group.loadFailed'));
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
        await recipientGroupApi.update(Number(id), submitData);
        message.success(t('group.updateSuccess'));
      } else {
        await recipientGroupApi.create(submitData);
        message.success(t('group.createSuccess'));
      }
      navigate('/recipient-groups');
    } catch (error) {
      console.error('Failed to save recipient group:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: 24 }}>
      {/* Page Header */}
      <div style={{ marginBottom: 24 }}>
        <Title level={4} style={{ marginBottom: 8, marginTop: 0 }}>
          {isEdit ? t('group.editTitle') : t('group.createTitle')}
        </Title>
        <Text type="secondary">
          {isEdit ? t('group.editDescription') : t('group.createDescription')}
        </Text>
      </div>

      <Card style={{ maxWidth: 800 }}>
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          initialValues={{ status: 'active', recipient_ids: [], default_usage: 'to' }}
        >
          <Form.Item
            name="name"
            label={t('group.fields.name')}
            rules={[{ required: true, message: t('group.fields.nameRequired') }]}
          >
            <Input placeholder={t('group.fields.namePlaceholder')} />
          </Form.Item>

          <Form.Item
            name="description"
            label={t('group.fields.description')}
          >
            <TextArea rows={3} placeholder={t('group.fields.descriptionPlaceholder')} />
          </Form.Item>

          <Form.Item
            name="default_usage"
            label={t('group.fields.defaultUsage')}
            tooltip={t('group.fields.defaultUsageTip')}
            initialValue="to"
          >
            <Select>
              <Select.Option value="to">{t('group.usage.to')}</Select.Option>
              <Select.Option value="cc">{t('group.usage.cc')}</Select.Option>
              <Select.Option value="both">{t('group.usage.both')}</Select.Option>
            </Select>
          </Form.Item>

          <Form.Item
            name="recipient_ids"
            label={t('group.fields.selectMembers')}
            rules={[{ required: true, message: t('group.fields.nameRequired') }]}
          >
            <Select
              mode="multiple"
              placeholder={t('group.fields.selectMembers')}
              options={recipients.map(r => ({
                label: `${r.name} (${r.email})`,
                value: r.id
              }))}
              showSearch
              filterOption={(input, option) =>
                (option?.label ?? '').toLowerCase().includes(input.toLowerCase())
              }
            />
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
              <Button onClick={() => navigate('/recipient-groups')}>
                {t('form.buttons.cancel')}
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
};

export default RecipientGroupForm;
