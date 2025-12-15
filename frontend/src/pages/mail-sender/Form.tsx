import React, { useEffect, useState } from 'react';
import { Form, Input, Button, Card, Space, Typography, message, InputNumber, Switch } from 'antd';
import { useNavigate, useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { mailSenderApi } from '../../api/mailSender';

const { Title, Text } = Typography;
const { TextArea } = Input;

const MailSenderForm: React.FC = () => {
  const { t } = useTranslation('mailSender');
  const { t: tc } = useTranslation('common');
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [hasPassword, setHasPassword] = useState(false);
  const isEdit = !!id;

  useEffect(() => {
    if (isEdit) {
      loadSender();
    }
  }, [id]);

  const loadSender = async () => {
    try {
      const response: any = await mailSenderApi.get(Number(id));
      form.setFieldsValue(response);
      setHasPassword(response.has_password || false);
    } catch (error) {
      console.error('Failed to load sender:', error);
    }
  };

  const handleSubmit = async (values: any) => {
    setLoading(true);
    try {
      if (isEdit) {
        await mailSenderApi.update(Number(id), values);
        message.success(t('form.updateSuccess'));
      } else {
        await mailSenderApi.create(values);
        message.success(t('form.createSuccess'));
      }
      navigate('/mail-senders');
    } catch (error) {
      console.error('Failed to save sender:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: 24 }}>
      <div style={{ marginBottom: 24 }}>
        <Title level={4} style={{ marginBottom: 8, marginTop: 0 }}>
          {isEdit ? t('form.editTitle') : t('form.createTitle')}
        </Title>
        <Text type="secondary">
          {isEdit ? t('form.editDescription') : t('form.createDescription')}
        </Text>
      </div>

      <Card style={{ maxWidth: 820 }}>
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          initialValues={{ use_tls: true, is_active: true, is_default: false }}
        >
          <Form.Item
            name="name"
            label={t('form.fields.name')}
            rules={[{ required: true, message: t('form.fields.nameRequired') }]}
          >
            <Input placeholder={t('form.fields.name')} />
          </Form.Item>

          <Form.Item
            name="email"
            label={t('form.fields.email')}
            rules={[{ required: true, message: t('form.fields.emailRequired') }]}
          >
            <Input type="email" placeholder={t('form.fields.email')} />
          </Form.Item>

          <Form.Item
            name="display_name"
            label={t('form.fields.displayName')}
          >
            <Input placeholder={t('form.fields.displayName')} />
          </Form.Item>

          <Form.Item
            name="reply_to"
            label={t('form.fields.replyTo')}
          >
            <Input placeholder={t('form.fields.replyTo')} />
          </Form.Item>

          <Form.Item
            name="smtp_host"
            label={t('form.fields.smtpHost')}
          >
            <Input placeholder={t('form.fields.smtpHost')} />
          </Form.Item>

          <Form.Item
            name="smtp_port"
            label={t('form.fields.smtpPort')}
          >
            <InputNumber style={{ width: '100%' }} placeholder="465 / 587" />
          </Form.Item>

          <Form.Item
            name="smtp_username"
            label={t('form.fields.smtpUser')}
          >
            <Input placeholder={t('form.fields.smtpUser')} />
          </Form.Item>

          <Form.Item
            name="smtp_password"
            label={t('form.fields.smtpPassword')}
            extra={isEdit && hasPassword ? t('form.fields.smtpPasswordKeepHint') : t('form.fields.smtpPasswordPlaceholder')}
          >
            <Input.Password
              placeholder={isEdit && hasPassword ? '••••••••' : t('form.fields.smtpPassword')}
            />
          </Form.Item>

          <Form.Item name="use_tls" label={t('form.fields.useTls')} valuePropName="checked">
            <Switch />
          </Form.Item>

          <Form.Item name="is_default" label={t('form.fields.isDefault')} valuePropName="checked">
            <Switch />
          </Form.Item>

          <Form.Item name="is_active" label={t('form.fields.isActive')} valuePropName="checked">
            <Switch />
          </Form.Item>

          <Form.Item
            name="remark"
            label={t('form.fields.remark')}
          >
            <TextArea rows={3} placeholder={t('form.fields.remark')} />
          </Form.Item>

          <Form.Item>
            <Space>
              <Button type="primary" htmlType="submit" loading={loading}>
                {tc('buttons.save')}
              </Button>
              <Button onClick={() => navigate('/mail-senders')}>
                {tc('buttons.cancel')}
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
};

export default MailSenderForm;
