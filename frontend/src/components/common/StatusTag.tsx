import React from 'react';
import { Tag } from 'antd';
import { useTranslation } from 'react-i18next';
import type { Status } from '../../types/common';

interface StatusTagProps {
  status: Status;
}

const statusColorMap: Record<Status, string> = {
  // Green = active/success
  active: 'green',
  success: 'green',

  // Gray = inactive/draft
  inactive: 'default',
  draft: 'default',

  // Orange = pending/paused
  pending: 'orange',
  paused: 'orange',
  pending_approval: 'orange',

  // Red = failed/disabled/rejected
  failed: 'red',
  disabled: 'red',
  rejected: 'red',

  // Blue = running
  running: 'blue',

  // Yellow = cancelled
  cancelled: 'warning',

  // Volcano = pending_delete
  pending_delete: 'volcano',
};

const StatusTag: React.FC<StatusTagProps> = ({ status }) => {
  const { t } = useTranslation();

  // Handle undefined/null status
  if (!status) {
    return <Tag color="default">-</Tag>;
  }

  const color = statusColorMap[status] || 'default';
  const text = t(`common:status.${status}`, { defaultValue: status });

  return <Tag color={color}>{text}</Tag>;
};

export default StatusTag;
