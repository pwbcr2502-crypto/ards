import React from 'react';
import { Form, Input, Select, Button, Space, Row, Col, Card, DatePicker } from 'antd';
import { SearchOutlined, ReloadOutlined } from '@ant-design/icons';
import { useTranslation } from 'react-i18next';

const { RangePicker } = DatePicker;

export interface FilterItem {
  name: string;
  label: string;
  type: 'input' | 'select' | 'date_range';
  options?: { label: string; value: string | number }[];
  placeholder?: string;
  style?: React.CSSProperties;
}

interface FilterBarProps {
  filters: FilterItem[];
  onSearch: (values: any) => void;
  onReset?: () => void;
}

const FilterBar: React.FC<FilterBarProps> = ({ filters, onSearch, onReset }) => {
  const [form] = Form.useForm();
  const { t } = useTranslation();

  const handleReset = () => {
    form.resetFields();
    if (onReset) {
      onReset();
    }
  };

  return (
    <Card style={{ marginBottom: 16 }} bodyStyle={{ paddingBottom: 8 }}>
      <Form form={form} onFinish={onSearch} layout="vertical">
        <Row gutter={16} align="bottom">
          {filters.map((filter) => (
            <Col xs={24} sm={12} md={8} lg={6} key={filter.name}>
              <Form.Item name={filter.name} label={filter.label}>
                {filter.type === 'input' ? (
                  <Input
                    placeholder={filter.placeholder || t('common:placeholder.pleaseInput', { field: filter.label })}
                    style={filter.style}
                  />
                ) : filter.type === 'select' ? (
                  <Select
                    placeholder={filter.placeholder || t('common:placeholder.pleaseSelect', { field: filter.label })}
                    allowClear
                    options={filter.options}
                    style={filter.style}
                  />
                ) : (
                  <RangePicker style={{ width: '100%', ...filter.style }} />
                )}
              </Form.Item>
            </Col>
          ))}
          <Col xs={24} sm={12} md={8} lg={6}>
            <Form.Item label=" " style={{ marginBottom: 24 }}>
              <Space>
                <Button type="primary" htmlType="submit" icon={<SearchOutlined />}>
                  {t('common:common.search')}
                </Button>
                <Button onClick={handleReset} icon={<ReloadOutlined />}>
                  {t('common:common.reset')}
                </Button>
              </Space>
            </Form.Item>
          </Col>
        </Row>
      </Form>
    </Card>
  );
};

export default FilterBar;
