import React, { useState, useEffect } from 'react';
import { Form, Input, Select, Button, Card, Space, message, Steps, TimePicker, InputNumber, Row, Col, Typography, Divider, Alert, Spin } from 'antd';
import { PlusOutlined, DeleteOutlined, SearchOutlined } from '@ant-design/icons';
import { useNavigate, useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import dayjs from 'dayjs';
import { taskApi } from '../../api/task';
import { scriptApi } from '../../api/script';
import { recipientGroupApi } from '../../api/recipient';
import { mailTemplateApi } from '../../api/mailTemplate';
import { mailSenderApi } from '../../api/mailSender';
import { UpdateTaskRequest, ScheduleConfig } from '../../types/task';
import { SQLScript } from '../../types/script';
import { RecipientGroup } from '../../types/recipient';
import { MailTemplate } from '../../types/mailTemplate';
import { MailSender } from '../../types/mailSender';
import {
  CRON_TEMPLATES,
  generateCronExpression,
  parseNaturalLanguage,
  getCronDescription,
  validateCronExpression,
  getNextRunTimes
} from '../../utils/cronParser';

const { TextArea } = Input;
const { Title, Text } = Typography;

const EditTask: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { t } = useTranslation(['task', 'common']);
  const [form] = Form.useForm();
  const [current, setCurrent] = useState(0);
  const [loading, setLoading] = useState(false);
  const [initialLoading, setInitialLoading] = useState(true);
  const [scripts, setScripts] = useState<SQLScript[]>([]);
  const [selectedScript, setSelectedScript] = useState<SQLScript | null>(null);
  const [scheduleType, setScheduleType] = useState<'once' | 'daily' | 'weekly' | 'monthly' | 'cron' | 'manual'>('daily');
  const [recipientGroupsTo, setRecipientGroupsTo] = useState<RecipientGroup[]>([]);
  const [recipientGroupsCc, setRecipientGroupsCc] = useState<RecipientGroup[]>([]);
  const [mailTemplates, setMailTemplates] = useState<MailTemplate[]>([]);
  const [mailSenders, setMailSenders] = useState<MailSender[]>([]);
  const [scriptFilters, setScriptFilters] = useState<{
    report_period?: string;
    target_department?: string;
  }>({});
  const [naturalLanguageInput, setNaturalLanguageInput] = useState('');
  const [cronPreview, setCronPreview] = useState<{
    cron: string;
    description: string;
    nextRuns: string[];
  } | null>(null);
  const { i18n } = useTranslation();

  useEffect(() => {
    if (id) {
      loadTaskData();
      loadScripts(scriptFilters);
      loadRecipientGroups('to');
      loadRecipientGroups('cc');
      loadMailTemplates();
      loadMailSenders();
    }
  }, [id]);

  useEffect(() => {
    if (!initialLoading) {
      loadScripts(scriptFilters);
    }
  }, [scriptFilters]);

  const loadTaskData = async () => {
    try {
      const task = await taskApi.get(Number(id)) as any;

      // Parse times from schedule config
      let times: any[] = [];
      if (task.schedule_config?.times && Array.isArray(task.schedule_config.times)) {
        times = task.schedule_config.times.map((t: string) => dayjs(t, 'HH:mm'));
      } else if (task.schedule_config?.time) {
        times = [dayjs(task.schedule_config.time, 'HH:mm')];
      }

      // Set script filters from task
      if (task.script_report_period || task.script_target_department) {
        setScriptFilters({
          report_period: task.script_report_period,
          target_department: task.script_target_department
        });
      }

      // Pre-fill form
      form.setFieldsValue({
        name: task.name,
        description: task.description,
        script_id: task.script_id,
        schedule_type: task.schedule_type,
        times: times,
        day_of_week: task.schedule_config?.day_of_week,
        day_of_month: task.schedule_config?.day_of_month,
        cron_expression: task.schedule_config?.cron_expression,
        export_format: task.export_format,
        parameters: task.parameters,
        mail_sender_id: task.email_config?.mail_sender_id,
        mail_template_id: task.email_config?.mail_template_id,
        email_subject: task.email_config?.subject_template,
        email_body: task.email_config?.body_template,
        email_to_group_ids: task.email_config?.to_group_ids || [],
        email_cc_group_ids: task.email_config?.cc_group_ids || [],
        email_recipients: task.email_config?.recipients,
        email_cc_recipients: task.email_config?.cc_recipients,
      });

      setScheduleType(task.schedule_type);

      // Find and set selected script
      const script = scripts.find(s => s.id === task.script_id);
      if (script) {
        setSelectedScript(script);
      }

      // Update cron preview if cron expression exists
      if (task.schedule_config?.cron_expression) {
        updateCronPreview(task.schedule_config.cron_expression);
      }
    } catch (error) {
      console.error('Failed to load task:', error);
      message.error(t('task:edit.loadFailed'));
      navigate('/tasks');
    } finally {
      setInitialLoading(false);
    }
  };

  const loadScripts = async (filters?: { report_period?: string; target_department?: string }) => {
    try {
      const response = await scriptApi.list({
        page: 1,
        page_size: 100,
        status: 'active',
        ...filters
      }) as any;
      setScripts(response.items || []);
    } catch (error) {
      console.error('Failed to load scripts:', error);
    }
  };

  const loadRecipientGroups = async (usage: 'to' | 'cc') => {
    try {
      const response = await recipientGroupApi.list({ page: 1, page_size: 100, status: 'active', usage }) as any;
      if (usage === 'to') {
        setRecipientGroupsTo(response.items || []);
      } else {
        setRecipientGroupsCc(response.items || []);
      }
    } catch (error) {
      console.error('Failed to load recipient groups:', error);
    }
  };

  const loadMailTemplates = async () => {
    try {
      const response = await mailTemplateApi.list({ page: 1, page_size: 100, is_active: true }) as any;
      setMailTemplates(response.items || []);
    } catch (error) {
      console.error('Failed to load mail templates:', error);
    }
  };

  const loadMailSenders = async () => {
    try {
      const response = await mailSenderApi.list({ page: 1, page_size: 50, status: 'active' }) as any;
      setMailSenders(response.items || []);
    } catch (error) {
      console.error('Failed to load mail senders:', error);
    }
  };

  const handleScriptChange = (scriptId: number) => {
    const script = scripts.find(s => s.id === scriptId);
    setSelectedScript(script || null);
  };

  // Handle template selection
  const handleTemplateSelect = (templateId: string) => {
    const template = CRON_TEMPLATES.find(t => t.id === templateId);
    if (!template) return;

    // Set schedule type to cron
    setScheduleType('cron');
    form.setFieldsValue({
      schedule_type: 'cron',
      cron_expression: template.cron
    });

    // Update preview
    updateCronPreview(template.cron);
  };

  // Parse natural language input
  const handleNaturalLanguageParse = () => {
    const lang = i18n.language.startsWith('zh') ? 'zh' : 'en';
    const result = parseNaturalLanguage(naturalLanguageInput, lang);

    if (!result) {
      message.error(t('task:create.fields.parseFailed'));
      return;
    }

    // Update form fields based on parsed result
    setScheduleType(result.type);
    form.setFieldsValue({
      schedule_type: result.type,
      times: result.times.map(t => dayjs(t, 'HH:mm'))
    });

    if (result.daysOfWeek) {
      form.setFieldsValue({ day_of_week: result.daysOfWeek });
    }

    if (result.daysOfMonth) {
      form.setFieldsValue({ day_of_month: result.daysOfMonth });
    }

    // Generate and preview cron
    try {
      const cron = generateCronExpression(
        result.type,
        result.times,
        result.daysOfWeek,
        result.daysOfMonth
      );
      updateCronPreview(cron);
      message.success(t('task:create.fields.parseSuccess'));
    } catch (error) {
      console.error('Failed to generate cron:', error);
    }
  };

  // Update cron preview
  const updateCronPreview = (cron: string) => {
    if (!validateCronExpression(cron)) {
      setCronPreview(null);
      return;
    }

    const lang = i18n.language.startsWith('zh') ? 'zh' : 'en';
    const description = getCronDescription(cron, lang);
    const nextRuns = getNextRunTimes(cron, 3);

    setCronPreview({
      cron,
      description,
      nextRuns
    });
  };

  // Generate cron from form values
  const generateCronFromForm = () => {
    const times = form.getFieldValue('times');
    const dayOfWeek = form.getFieldValue('day_of_week');
    const dayOfMonth = form.getFieldValue('day_of_month');

    if (!times || times.length === 0) return;

    const timeStrings = times.map((t: any) => t.format('HH:mm'));

    try {
      let cron: string;
      switch (scheduleType) {
        case 'daily':
          cron = generateCronExpression('daily', timeStrings);
          break;
        case 'weekly':
          if (!dayOfWeek) return;
          const daysOfWeek = Array.isArray(dayOfWeek) ? dayOfWeek : [dayOfWeek];
          cron = generateCronExpression('weekly', timeStrings, daysOfWeek);
          break;
        case 'monthly':
          if (!dayOfMonth) return;
          const daysOfMonth = Array.isArray(dayOfMonth) ? dayOfMonth : [dayOfMonth];
          cron = generateCronExpression('monthly', timeStrings, undefined, daysOfMonth);
          break;
        default:
          return;
      }
      updateCronPreview(cron);
    } catch (error) {
      console.error('Failed to generate cron:', error);
    }
  };

  const next = async () => {
    try {
      await form.validateFields();
      setCurrent(current + 1);
    } catch (error) {
      console.error('Validation failed:', error);
    }
  };

  const prev = () => {
    setCurrent(current - 1);
  };

  const handleSubmit = async () => {
    try {
      // Validate current step first
      await form.validateFields();

      // Get ALL form values including from unmounted steps
      const values = form.getFieldsValue(true);

      const scheduleConfig: ScheduleConfig = {};

      // Handle new times array (preferred)
      if (values.times && values.times.length > 0) {
        scheduleConfig.times = values.times.map((t: any) => t.format('HH:mm'));
        // Also set first time as legacy 'time' field for backward compatibility
        scheduleConfig.time = values.times[0].format('HH:mm');
      } else if (values.time) {
        // Fallback to single time field
        scheduleConfig.time = values.time.format('HH:mm');
      }

      if (values.day_of_week !== undefined) {
        scheduleConfig.day_of_week = values.day_of_week;
      }
      if (values.day_of_month !== undefined) {
        scheduleConfig.day_of_month = values.day_of_month;
      }
      if (values.cron_expression) {
        scheduleConfig.cron_expression = values.cron_expression;
      }

      const emails = values.email_recipients?.split(',').map((e: string) => e.trim()).filter((e: string) => e);
      const ccEmails = values.email_cc_recipients?.split(',').map((e: string) => e.trim()).filter((e: string) => e);

      const data: UpdateTaskRequest = {
        name: values.name,
        description: values.description,
        script_id: values.script_id,
        schedule_type: values.schedule_type,
        schedule_config: scheduleConfig,
        export_format: values.export_format,
        email_recipients: emails,
        recipient_group_ids: [],
        parameters: values.parameters,
      };

      setLoading(true);
      await taskApi.update(Number(id), data);

      // Upsert email config when task is updated and email data is provided
      const mailTemplateId = values.mail_template_id as number | undefined;
      const subjectInput = values.email_subject as string | undefined;
      const bodyInput = values.email_body as string | undefined;
      const hasRecipients = (emails && emails.length > 0) || (ccEmails && ccEmails.length > 0);
      const hasGroups = (values.email_to_group_ids && values.email_to_group_ids.length > 0) || (values.email_cc_group_ids && values.email_cc_group_ids.length > 0);
      const hasEmailConfig = hasRecipients || hasGroups || mailTemplateId || subjectInput || bodyInput;

      if (hasEmailConfig) {
        const selectedTemplate = mailTemplates.find(t => t.id === mailTemplateId);
        const payload = {
          recipients: (emails || []).join(','),
          cc_recipients: (ccEmails || []).join(','),
          subject_template: subjectInput || selectedTemplate?.subject_template || values.name || 'Report',
          body_template: bodyInput || selectedTemplate?.body_template || '',
          mail_template_id: mailTemplateId,
          mail_sender_id: values.mail_sender_id,
          to_group_ids: values.email_to_group_ids || [],
          cc_group_ids: values.email_cc_group_ids || [],
          is_enabled: true,
          send_on_success: true,
          send_on_failure: true,
        };

        if (payload.recipients || payload.cc_recipients || payload.to_group_ids.length || payload.cc_group_ids.length || payload.mail_template_id) {
          await taskApi.upsertEmailConfig(Number(id), payload);
        }
      }

      message.success(t('task:edit.updateSuccess'));
      navigate('/tasks');
    } catch (error) {
      console.error('Failed to update task:', error);
    } finally {
      setLoading(false);
    }
  };

  const steps = [
    {
      title: t('task:create.steps.basic'),
      description: t('task:create.steps.basicDescription'),
      content: (
        <Card title={t('task:create.sections.basic')}>
          <Row gutter={24}>
            <Col span={12}>
              <Form.Item
                name="name"
                label={t('task:create.fields.name')}
                rules={[{ required: true, message: t('task:create.fields.nameRequired') }]}
              >
                <Input placeholder={t('task:create.fields.namePlaceholder')} />
              </Form.Item>
            </Col>
          </Row>
          <Row gutter={24}>
            <Col span={12}>
              <Form.Item label={t('task:create.fields.reportPeriodFilter')}>
                <Select
                  placeholder={t('task:create.fields.reportPeriodFilterPlaceholder')}
                  allowClear
                  value={scriptFilters.report_period}
                  onChange={(value) => setScriptFilters({ ...scriptFilters, report_period: value })}
                >
                  <Select.Option value="daily">{t('script:create.fields.reportPeriodDaily')}</Select.Option>
                  <Select.Option value="weekly">{t('script:create.fields.reportPeriodWeekly')}</Select.Option>
                  <Select.Option value="semi_monthly">{t('script:create.fields.reportPeriodSemiMonthly')}</Select.Option>
                  <Select.Option value="monthly">{t('script:create.fields.reportPeriodMonthly')}</Select.Option>
                  <Select.Option value="quarterly">{t('script:create.fields.reportPeriodQuarterly')}</Select.Option>
                  <Select.Option value="annual">{t('script:create.fields.reportPeriodAnnual')}</Select.Option>
                  <Select.Option value="other">{t('script:create.fields.reportPeriodOther')}</Select.Option>
                </Select>
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item label={t('task:create.fields.targetDepartmentFilter')}>
                <Select
                  placeholder={t('task:create.fields.targetDepartmentFilterPlaceholder')}
                  allowClear
                  value={scriptFilters.target_department}
                  onChange={(value) => setScriptFilters({ ...scriptFilters, target_department: value })}
                >
                  <Select.Option value="business">{t('script:create.fields.targetDepartmentBusiness')}</Select.Option>
                  <Select.Option value="finance">{t('script:create.fields.targetDepartmentFinance')}</Select.Option>
                  <Select.Option value="compliance">{t('script:create.fields.targetDepartmentCompliance')}</Select.Option>
                  <Select.Option value="risk">{t('script:create.fields.targetDepartmentRisk')}</Select.Option>
                  <Select.Option value="internal_audit">{t('script:create.fields.targetDepartmentInternalAudit')}</Select.Option>
                  <Select.Option value="other">{t('script:create.fields.targetDepartmentOther')}</Select.Option>
                </Select>
              </Form.Item>
            </Col>
          </Row>
          <Row gutter={24}>
            <Col span={12}>
              <Form.Item
                name="script_id"
                label={t('task:create.fields.script')}
                rules={[{ required: true, message: t('task:create.fields.scriptRequired') }]}
              >
                <Select
                  placeholder={t('task:create.fields.scriptPlaceholder')}
                  options={scripts.map(s => ({ label: s.name, value: s.id }))}
                  onChange={handleScriptChange}
                />
              </Form.Item>
            </Col>
          </Row>
          <Row>
            <Col span={24}>
              <Form.Item name="description" label={t('task:create.fields.description')}>
                <TextArea rows={4} placeholder={t('task:create.fields.descriptionPlaceholder')} />
              </Form.Item>
            </Col>
          </Row>
        </Card>
      ),
    },
    {
      title: t('task:create.steps.schedule'),
      description: t('task:create.steps.scheduleDescription'),
      content: (
        <Card title={t('task:create.sections.schedule')}>
          <Row gutter={24}>
            <Col span={12}>
              <Form.Item
                name="schedule_type"
                label={t('task:create.fields.scheduleType')}
                rules={[{ required: true }]}
                initialValue="daily"
              >
                <Select
                  options={[
                    { label: t('task:create.schedule.manual'), value: 'manual' },
                    { label: t('task:create.schedule.once'), value: 'once' },
                    { label: t('task:create.schedule.daily'), value: 'daily' },
                    { label: t('task:create.schedule.weekly'), value: 'weekly' },
                    { label: t('task:create.schedule.monthly'), value: 'monthly' },
                    { label: t('task:create.schedule.cron'), value: 'cron' },
                  ]}
                  onChange={(value) => {
                    setScheduleType(value);
                    if (value === 'cron' || value === 'manual' || value === 'once') {
                      setCronPreview(null);
                    }
                  }}
                />
              </Form.Item>
            </Col>
            <Col span={12}>
              {scheduleType !== 'cron' && scheduleType !== 'once' && scheduleType !== 'manual' && (
                <Form.Item
                  name="template_select"
                  label={t('task:create.fields.templateSelect')}
                >
                  <Select
                    allowClear
                    placeholder={t('task:create.fields.templatePlaceholder')}
                    onChange={handleTemplateSelect}
                    options={CRON_TEMPLATES.filter(t => {
                      if (scheduleType === 'daily') return t.category === 'daily';
                      if (scheduleType === 'weekly') return t.category === 'weekly';
                      if (scheduleType === 'monthly') return t.category === 'monthly';
                      return true;
                    }).map(tpl => ({
                      label: i18n.language.startsWith('zh') ? tpl.label_zh : tpl.label_en,
                      value: tpl.id
                    }))}
                  />
                </Form.Item>
              )}
            </Col>
          </Row>

          {scheduleType === 'manual' && (
            <Alert
              type="info"
              showIcon
              message={t('task:create.fields.manualDescription')}
              description={t('task:create.fields.manualHint')}
              style={{ marginTop: 16 }}
            />
          )}

          {scheduleType !== 'cron' && scheduleType !== 'once' && scheduleType !== 'manual' && (
            <>
              <Row gutter={24}>
                <Col span={24}>
                  <Form.Item label={t('task:create.fields.naturalLanguageInput')}>
                    <Input.Search
                      placeholder={t('task:create.fields.naturalLanguagePlaceholder')}
                      enterButton={<><SearchOutlined /> {t('task:create.fields.parseButton')}</>}
                      value={naturalLanguageInput}
                      onChange={(e) => setNaturalLanguageInput(e.target.value)}
                      onSearch={handleNaturalLanguageParse}
                      style={{ width: '100%' }}
                    />
                  </Form.Item>
                </Col>
              </Row>

              <Divider />

              <Form.List name="times">
                {(fields, { add, remove }) => (
                  <>
                    <Form.Item label={t('task:create.fields.timesLabel')}>
                      {fields.map((field) => (
                        <Space key={field.key} style={{ display: 'flex', marginBottom: 8 }} align="baseline">
                          <Form.Item
                            {...field}
                            rules={[{ required: true, message: t('task:create.fields.timeRequired') }]}
                            noStyle
                          >
                            <TimePicker
                              format="HH:mm"
                              style={{ width: 200 }}
                              onChange={() => {
                                // Update cron preview when time changes
                                setTimeout(generateCronFromForm, 100);
                              }}
                            />
                          </Form.Item>
                          {fields.length > 1 && (
                            <Button
                              type="text"
                              danger
                              icon={<DeleteOutlined />}
                              onClick={() => {
                                remove(field.name);
                                setTimeout(generateCronFromForm, 100);
                              }}
                            />
                          )}
                        </Space>
                      ))}
                      {fields.length < 5 && (
                        <Button
                          type="dashed"
                          onClick={() => add()}
                          icon={<PlusOutlined />}
                          style={{ width: '200px' }}
                        >
                          {t('task:create.fields.addTime')}
                        </Button>
                      )}
                      {fields.length >= 5 && (
                        <Text type="secondary" style={{ display: 'block', marginTop: 8 }}>
                          {t('task:create.fields.maxTimesReached')}
                        </Text>
                      )}
                    </Form.Item>
                  </>
                )}
              </Form.List>
            </>
          )}

          <Row gutter={24}>
            <Col span={12}>
              {scheduleType === 'weekly' && (
                <Form.Item
                  name="day_of_week"
                  label={t('task:create.fields.dayOfWeek')}
                  rules={[{ required: true }]}
                >
                  <Select
                    mode="multiple"
                    options={[
                      { label: t('task:create.weekDays.monday'), value: 1 },
                      { label: t('task:create.weekDays.tuesday'), value: 2 },
                      { label: t('task:create.weekDays.wednesday'), value: 3 },
                      { label: t('task:create.weekDays.thursday'), value: 4 },
                      { label: t('task:create.weekDays.friday'), value: 5 },
                      { label: t('task:create.weekDays.saturday'), value: 6 },
                      { label: t('task:create.weekDays.sunday'), value: 0 },
                    ]}
                    onChange={() => setTimeout(generateCronFromForm, 100)}
                  />
                </Form.Item>
              )}
              {scheduleType === 'monthly' && (
                <Form.Item
                  name="day_of_month"
                  label={t('task:create.fields.dayOfMonth')}
                  rules={[{ required: true }]}
                >
                  <Select
                    mode="multiple"
                    options={Array.from({ length: 31 }, (_, i) => ({
                      label: (i + 1).toString(),
                      value: i + 1
                    }))}
                    placeholder={t('task:create.fields.dayOfMonthPlaceholder')}
                    onChange={() => setTimeout(generateCronFromForm, 100)}
                  />
                </Form.Item>
              )}
            </Col>
          </Row>

          {scheduleType === 'cron' && (
            <Row>
              <Col span={24}>
                <Form.Item
                  name="cron_expression"
                  label={t('task:create.fields.cronExpression')}
                  rules={[{ required: true, message: t('task:create.fields.cronExpressionRequired') }]}
                >
                  <Input
                    placeholder={t('task:create.fields.cronExpressionPlaceholder')}
                    onChange={(e) => updateCronPreview(e.target.value)}
                  />
                </Form.Item>
              </Col>
            </Row>
          )}

          {cronPreview && scheduleType !== 'manual' && (
            <>
              <Divider />
              <Alert
                type="info"
                message={t('task:create.fields.cronPreview')}
                description={
                  <div>
                    <div><strong>{t('task:create.fields.cronExpression')}:</strong> <code>{cronPreview.cron}</code></div>
                    <div style={{ marginTop: 8 }}><strong>{t('task:create.fields.cronDescription')}:</strong> {cronPreview.description}</div>
                    {cronPreview.nextRuns.length > 0 && (
                      <div style={{ marginTop: 8 }}>
                        <strong>{t('task:create.fields.nextRuns')}:</strong>
                        <ul style={{ marginTop: 4, marginBottom: 0 }}>
                          {cronPreview.nextRuns.map((time, idx) => (
                            <li key={idx}>{dayjs(time).format('YYYY-MM-DD HH:mm:ss')}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                }
              />
            </>
          )}
        </Card>
      ),
    },
    {
      title: t('task:create.steps.export'),
      description: t('task:create.steps.exportDescription'),
      content: (
        <Card title={t('task:create.sections.export')}>
          <Row gutter={24}>
            <Col span={12}>
              <Form.Item
                name="export_format"
                label={t('task:create.fields.exportFormat')}
                rules={[{ required: true }]}
                initialValue="excel"
              >
                <Select
                  options={[
                    { label: t('task:create.formats.excel'), value: 'excel' },
                    { label: t('task:create.formats.csv'), value: 'csv' },
                    { label: t('task:create.formats.pdf'), value: 'pdf' },
                  ]}
                />
              </Form.Item>
            </Col>
          </Row>
          <Divider />

          <Row gutter={24}>
            <Col span={12}>
              <Form.Item
                name="mail_sender_id"
                label={t('task:create.fields.mailSender')}
                tooltip={t('task:create.fields.mailSenderTip')}
              >
                <Select
                  allowClear
                  placeholder={t('task:create.fields.mailSenderPlaceholder')}
                  options={mailSenders.map(sender => ({
                    label: `${sender.display_name || sender.name} (${sender.email})${sender.is_default ? ` · ${t('task:create.fields.default')}` : ''}`,
                    value: sender.id
                  }))}
                />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="mail_template_id"
                label={t('task:create.fields.mailTemplate')}
              >
                <Select
                  allowClear
                  placeholder={t('task:create.fields.mailTemplatePlaceholder')}
                  options={mailTemplates.map(tpl => ({ label: tpl.name, value: tpl.id }))}
                  onChange={(value) => {
                    const tpl = mailTemplates.find(mt => mt.id === value);
                    if (tpl) {
                      form.setFieldsValue({
                        email_subject: tpl.subject_template,
                        email_body: tpl.body_template,
                      });
                    } else {
                      form.setFieldsValue({ email_subject: undefined, email_body: undefined });
                    }
                  }}
                />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={24}>
            <Col span={12}>
              <Form.Item
                name="email_subject"
                label={t('task:create.fields.emailSubject')}
              >
                <Input placeholder={t('task:create.fields.emailSubjectPlaceholder')} />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="email_body"
                label={t('task:create.fields.emailBody')}
              >
                <TextArea rows={3} placeholder={t('task:create.fields.emailBodyPlaceholder')} />
              </Form.Item>
            </Col>
          </Row>

          <Divider />

          <Row gutter={24}>
            <Col span={12}>
              <Form.Item
                name="email_to_group_ids"
                label={t('task:create.fields.toGroups')}
                tooltip={t('task:create.fields.recipientGroupsTooltip')}
              >
                <Select
                  mode="multiple"
                  placeholder={t('task:create.fields.toGroupsPlaceholder')}
                  options={recipientGroupsTo.map(g => {
                    const count = g.recipient_ids?.length ?? g.recipients?.length ?? 0;
                    return {
                      label: `${g.name} (${t('task:create.fields.recipientCount', { count })})`,
                      value: g.id
                    };
                  })}
                />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="email_cc_group_ids"
                label={t('task:create.fields.ccGroups')}
                tooltip={t('task:create.fields.ccGroupsTooltip')}
              >
                <Select
                  mode="multiple"
                  placeholder={t('task:create.fields.ccGroupsPlaceholder')}
                  options={recipientGroupsCc.map(g => {
                    const count = g.recipient_ids?.length ?? g.recipients?.length ?? 0;
                    return {
                      label: `${g.name} (${t('task:create.fields.recipientCount', { count })})`,
                      value: g.id
                    };
                  })}
                />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={24}>
            <Col span={12}>
              <Form.Item
                name="email_recipients"
                label={t('task:create.fields.additionalRecipients')}
                tooltip={t('task:create.fields.additionalRecipientsTooltip')}
              >
                <Input placeholder={t('task:create.fields.additionalRecipientsPlaceholder')} />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="email_cc_recipients"
                label={t('task:create.fields.additionalCcRecipients')}
                tooltip={t('task:create.fields.additionalCcRecipientsTooltip')}
              >
                <Input placeholder={t('task:create.fields.additionalCcRecipientsPlaceholder')} />
              </Form.Item>
            </Col>
          </Row>
          <Text type="secondary">{t('task:create.fields.dedupTip')}</Text>
        </Card>
      ),
    },
    {
      title: t('task:create.steps.parameters'),
      description: t('task:create.steps.parametersDescription'),
      content: (
        <Card title={t('task:create.sections.parameters')}>
          {selectedScript && selectedScript.parameters && selectedScript.parameters.length > 0 ? (
            <Row gutter={24}>
              {selectedScript.parameters.map((param) => (
                <Col span={12} key={param.name}>
                  <Form.Item
                    name={['parameters', param.name]}
                    label={param.name}
                    rules={[{ required: param.required, message: t('task:create.fields.parameterRequired', { name: param.name }) }]}
                    tooltip={param.description}
                  >
                    {param.type === 'number' ? (
                      <InputNumber style={{ width: '100%' }} placeholder={param.default_value} />
                    ) : param.type === 'boolean' ? (
                      <Select
                        options={[
                          { label: t('task:create.booleanOptions.yes'), value: true },
                          { label: t('task:create.booleanOptions.no'), value: false },
                        ]}
                      />
                    ) : param.type === 'date' ? (
                      <Input type="date" />
                    ) : param.type === 'datetime' ? (
                      <Input type="datetime-local" />
                    ) : (
                      <Input placeholder={param.default_value} />
                    )}
                  </Form.Item>
                </Col>
              ))}
            </Row>
          ) : (
            <div style={{ textAlign: 'center', padding: '40px', color: '#999' }}>
              {t('task:create.fields.noParameters')}
            </div>
          )}
        </Card>
      ),
    },
  ];

  if (initialLoading) {
    return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  }

  return (
    <div style={{ padding: 24 }}>
      {/* Page Header */}
      <div style={{ marginBottom: 24 }}>
        <Title level={4} style={{ marginBottom: 8, marginTop: 0 }}>{t('task:edit.title')}</Title>
        <Text type="secondary">{t('task:edit.description')}</Text>
      </div>

      <Card style={{ marginBottom: 24 }}>
        <Steps
          current={current}
          items={steps.map(s => ({ title: s.title, description: s.description }))}
        />
      </Card>

      <Form form={form} layout="vertical">
        <div style={{ minHeight: 300 }}>
          {steps[current].content}
        </div>

        <div style={{ marginTop: 24, textAlign: 'right' }}>
          <Space>
            <Button onClick={() => navigate('/tasks')}>{t('task:create.buttons.cancel')}</Button>
            {current > 0 && <Button onClick={prev}>{t('task:create.buttons.previous')}</Button>}
            {current < steps.length - 1 && (
              <Button type="primary" onClick={next}>
                {t('task:create.buttons.next')}
              </Button>
            )}
            {current === steps.length - 1 && (
              <Button type="primary" onClick={handleSubmit} loading={loading}>
                {t('common:common.save')}
              </Button>
            )}
          </Space>
        </div>
      </Form>
    </div>
  );
};

export default EditTask;
