import React, { useEffect, useState } from 'react';
import { Card, Form, Input, Switch, Button, Space, Typography, message, Divider } from 'antd';
import { useNavigate, useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { mailTemplateApi } from '../../api/mailTemplate';
import { MailTemplatePayload } from '../../types/mailTemplate';

const { Title, Text } = Typography;
const { TextArea } = Input;

const MailTemplateForm: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const isEdit = !!id;
  const navigate = useNavigate();
  const { t } = useTranslation('mailTemplate');
  const { t: tc } = useTranslation('common');
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (isEdit) {
      loadTemplate();
    }
  }, [id]);

  const loadTemplate = async () => {
    try {
      const response: any = await mailTemplateApi.get(Number(id));
      form.setFieldsValue(response);
    } catch (error) {
      console.error('Failed to load template:', error);
    }
  };

  const handleSubmit = async (values: MailTemplatePayload) => {
    setLoading(true);
    try {
      if (isEdit) {
        await mailTemplateApi.update(Number(id), values);
        message.success(t('form.updateSuccess'));
      } else {
        await mailTemplateApi.create(values);
        message.success(t('form.createSuccess'));
      }
      navigate('/mail-templates');
    } catch (error) {
      console.error('Failed to save template:', error);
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
          {t('list.description')}
        </Text>
      </div>

      <Card style={{ maxWidth: 900 }}>
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          initialValues={{ is_active: true, compress_enabled: false, encrypt_enabled: false }}
        >
          <Form.Item
            name="name"
            label={t('form.fields.name')}
            rules={[{ required: true, message: t('form.fields.nameRequired') }]}
          >
            <Input placeholder={t('form.fields.namePlaceholder')} />
          </Form.Item>

          <Form.Item
            name="description"
            label={t('form.fields.description')}
          >
            <Input placeholder={t('form.fields.descriptionPlaceholder')} />
          </Form.Item>

          <Form.Item
            name="subject_template"
            label={t('form.fields.subject')}
            rules={[{ required: true, message: t('form.fields.subjectRequired') }]}
          >
            <Input placeholder={t('form.fields.subjectPlaceholder')} />
          </Form.Item>

          <Form.Item
            name="body_template"
            label={t('form.fields.body')}
            rules={[{ required: true, message: t('form.fields.bodyRequired') }]}
          >
            <TextArea rows={6} placeholder={t('form.fields.bodyPlaceholder')} />
          </Form.Item>

          <Form.Item
            name="is_active"
            label={t('form.fields.status')}
            valuePropName="checked"
          >
            <Switch checkedChildren={tc('status.active')} unCheckedChildren={tc('status.inactive')} />
          </Form.Item>

          <Divider />
          <Typography.Title level={5} style={{ marginTop: 0 }}>{t('form.fields.attachments')}</Typography.Title>

          <Form.Item
            name="compress_enabled"
            label={t('form.fields.compressEnabled')}
            valuePropName="checked"
          >
            <Switch />
          </Form.Item>

          <Form.Item
            name="encrypt_enabled"
            label={t('form.fields.encryptEnabled')}
            valuePropName="checked"
          >
            <Switch />
          </Form.Item>

          <Form.Item
            name="encrypt_password"
            label={t('form.fields.encryptPassword')}
          >
            <Input.Password placeholder={t('form.fields.encryptPasswordPlaceholder')} />
          </Form.Item>

          <Form.Item
            name="encrypt_hint"
            label={t('form.fields.encryptHint')}
          >
            <Input placeholder={t('form.fields.encryptHintPlaceholder')} />
          </Form.Item>

          <Form.Item>
            <Space>
              <Button type="primary" htmlType="submit" loading={loading}>
                {t('form.buttons.save')}
              </Button>
              <Button onClick={() => navigate('/mail-templates')}>
                {t('form.buttons.cancel')}
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
};

export default MailTemplateForm;
