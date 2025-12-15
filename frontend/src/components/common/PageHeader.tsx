import React from 'react';
import { Typography, Button } from 'antd';
import { PlusOutlined } from '@ant-design/icons';

const { Title, Text } = Typography;

interface PageHeaderProps {
  title: string;
  description?: string;
  actionText?: string;
  actionIcon?: React.ReactNode;
  onAction?: () => void;
}

const PageHeader: React.FC<PageHeaderProps> = ({
  title,
  description,
  actionText,
  actionIcon = <PlusOutlined />,
  onAction,
}) => {
  return (
    <div style={{
      display: 'flex',
      justifyContent: 'space-between',
      alignItems: 'flex-start',
      marginBottom: 16
    }}>
      <div>
        <Title level={3} style={{ marginBottom: 4 }}>{title}</Title>
        {description && (
          <Text type="secondary" style={{ fontSize: 14 }}>{description}</Text>
        )}
      </div>
      {actionText && onAction && (
        <Button type="primary" icon={actionIcon} onClick={onAction}>
          {actionText}
        </Button>
      )}
    </div>
  );
};

export default PageHeader;
