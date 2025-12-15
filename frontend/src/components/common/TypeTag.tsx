import React from 'react';
import { Tag } from 'antd';
import {
  FileExcelOutlined,
  FileTextOutlined
} from '@ant-design/icons';

type DatabaseType = 'mysql' | 'postgresql' | 'oracle' | 'sqlserver' | 'sqlite';
type FormatType = 'excel' | 'csv' | 'xlsx';

interface TypeTagProps {
  type: DatabaseType | FormatType | string;
  category?: 'database' | 'format';
}

const databaseConfig: Record<string, { color: string; label: string }> = {
  mysql: { color: 'blue', label: 'MySQL' },
  postgresql: { color: 'cyan', label: 'PostgreSQL' },
  oracle: { color: 'red', label: 'Oracle' },
  sqlserver: { color: 'purple', label: 'SQL Server' },
  sqlite: { color: 'default', label: 'SQLite' },
};

const formatConfig: Record<string, { color: string; label: string; icon: React.ReactNode }> = {
  excel: { color: 'green', label: 'Excel', icon: <FileExcelOutlined /> },
  xlsx: { color: 'green', label: 'Excel', icon: <FileExcelOutlined /> },
  csv: { color: 'blue', label: 'CSV', icon: <FileTextOutlined /> },
};

const TypeTag: React.FC<TypeTagProps> = ({ type, category = 'database' }) => {
  const lowerType = type?.toLowerCase() || '';

  if (category === 'format') {
    const config = formatConfig[lowerType] || { color: 'default', label: type?.toUpperCase(), icon: null };
    return (
      <Tag color={config.color} icon={config.icon}>
        {config.label}
      </Tag>
    );
  }

  const config = databaseConfig[lowerType] || { color: 'default', label: type?.toUpperCase() };
  return <Tag color={config.color}>{config.label}</Tag>;
};

export default TypeTag;
