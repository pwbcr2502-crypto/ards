import React from 'react';
import { Card, Col, Row, Statistic } from 'antd';
import {
  DatabaseOutlined,
  FileTextOutlined,
  ScheduleOutlined,
  CheckCircleOutlined,
} from '@ant-design/icons';
import { useTranslation } from 'react-i18next';

interface StatCardsProps {
  stats: {
    datasources: number;
    scripts: number;
    tasks: number;
    successfulExecutions: number;
  };
  loading?: boolean;
}

const StatCards: React.FC<StatCardsProps> = ({ stats, loading }) => {
  const { t } = useTranslation('dashboard');

  const cards = [
    {
      title: t('stats.datasources'),
      value: stats.datasources,
      icon: <DatabaseOutlined style={{ fontSize: 24, color: '#1890ff' }} />,
      color: '#e6f7ff',
    },
    {
      title: t('stats.scripts'),
      value: stats.scripts,
      icon: <FileTextOutlined style={{ fontSize: 24, color: '#52c41a' }} />,
      color: '#f6ffed',
    },
    {
      title: t('stats.tasks'),
      value: stats.tasks,
      icon: <ScheduleOutlined style={{ fontSize: 24, color: '#faad14' }} />,
      color: '#fffbe6',
    },
    {
      title: t('stats.successfulExecutions'),
      value: stats.successfulExecutions,
      icon: <CheckCircleOutlined style={{ fontSize: 24, color: '#52c41a' }} />,
      color: '#f6ffed',
    },
  ];

  return (
    <Row gutter={16}>
      {cards.map((card, index) => (
        <Col xs={24} sm={12} lg={6} key={index}>
          <Card loading={loading} bordered={false} style={{ background: card.color }}>
            <Statistic
              title={card.title}
              value={card.value}
              prefix={card.icon}
            />
          </Card>
        </Col>
      ))}
    </Row>
  );
};

export default StatCards;
