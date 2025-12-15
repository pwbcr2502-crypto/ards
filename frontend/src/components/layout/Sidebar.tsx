import React, { useMemo } from 'react';
import { Layout, Menu } from 'antd';
import type { MenuProps } from 'antd';
import {
  DashboardOutlined,
  DatabaseOutlined,
  FileTextOutlined,
  ScheduleOutlined,
  HistoryOutlined,
  TeamOutlined,
  AuditOutlined,
  CodeOutlined,
  UserOutlined,
} from '@ant-design/icons';
import { useNavigate, useLocation } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useUserStore } from '../../stores/userStore';
import { PlayCircleOutlined } from '@ant-design/icons';

const { Sider } = Layout;

interface SidebarProps {
  collapsed: boolean;
}

const Sidebar: React.FC<SidebarProps> = ({ collapsed }) => {
  const navigate = useNavigate();
  const location = useLocation();
  const { t } = useTranslation();
  const { canEdit, canReview, isAdmin, isExecutor } = useUserStore();

  const menuItems = useMemo(() => {
    const items: MenuProps['items'] = [
      // Dashboard - visible to all
      {
        key: '/dashboard',
        icon: <DashboardOutlined />,
        label: t('common:menu.dashboard'),
      },
    ];

    // Development section - Operator/Admin only
    if (canEdit()) {
      items.push({
        key: 'development',
        icon: <CodeOutlined />,
        label: t('common:menu.development'),
        children: [
          {
            key: '/scripts',
            icon: <FileTextOutlined />,
            label: t('common:menu.scripts'),
          },
          {
            key: '/tasks',
            icon: <ScheduleOutlined />,
            label: t('common:menu.tasks'),
          },
          {
            key: '/datasources',
            icon: <DatabaseOutlined />,
            label: t('common:menu.datasources'),
          },
        ],
      });
    }

    // Task Execution - Executor only (when not operator/admin)
    // Shows tasks in read-only mode with execute capability
    if (isExecutor() && !canEdit()) {
      items.push({
        key: '/tasks',
        icon: <PlayCircleOutlined />,
        label: t('common:menu.taskExecution'),
      });
    }

    // Review Center - Reviewer/Admin only
    if (canReview()) {
      items.push({
        key: 'review-center',
        icon: <AuditOutlined />,
        label: t('common:menu.reviewCenter'),
        children: [
          {
            key: '/review/scripts',
            label: t('common:menu.scriptReview'),
          },
          {
            key: '/review/tasks',
            label: t('common:menu.taskReview'),
          },
          {
            key: '/review/history',
            label: t('common:menu.auditHistory'),
          },
        ],
      });
    }

    // Operations - visible to all authenticated
    items.push({
      key: '/executions',
      icon: <HistoryOutlined />,
      label: t('common:menu.executions'),
    });

    // Mail Management - visible to all authenticated
    items.push({
      key: 'recipients',
      icon: <TeamOutlined />,
      label: t('common:menu.recipients'),
      children: [
        {
          key: '/recipients',
          label: t('common:menu.recipientList'),
        },
        {
          key: '/recipient-groups',
          label: t('common:menu.recipientGroups'),
        },
        {
          key: '/mail-senders',
          label: t('common:menu.mailSenders'),
        },
        {
          key: '/mail-templates',
          label: t('common:menu.mailTemplates'),
        },
      ],
    });

    // User Management - Admin only
    if (isAdmin()) {
      items.push({
        key: 'user-management',
        icon: <UserOutlined />,
        label: t('common:menu.userManagement'),
        children: [
          {
            key: '/users',
            label: t('common:menu.userList'),
          },
          {
            key: '/roles',
            label: t('common:menu.roleManagement'),
          },
        ],
      });
    }

    return items;
  }, [canEdit, canReview, isAdmin, isExecutor, t]);

  const handleMenuClick = ({ key }: { key: string }) => {
    navigate(key);
  };

  const getSelectedKey = () => {
    const path = location.pathname;
    for (const item of menuItems) {
      if (!item) continue;
      if (typeof item.key === 'string' && path.startsWith(item.key)) {
        return item.key;
      }
      // Type guard: check if item has children property
      if ('children' in item && item.children) {
        for (const child of item.children) {
          if (typeof child?.key === 'string' && path.startsWith(child.key)) {
            return child.key;
          }
        }
      }
    }
    return '/dashboard';
  };

  return (
    <Sider collapsible collapsed={collapsed} trigger={null}>
      <div style={{
        height: 32,
        margin: 16,
        color: '#fff',
        fontSize: 18,
        fontWeight: 'bold',
        textAlign: 'center'
      }}>
        {collapsed ? t('common:app.title') : t('common:app.fullTitle')}
      </div>
      <Menu
        theme="dark"
        mode="inline"
        selectedKeys={[getSelectedKey()]}
        items={menuItems}
        onClick={handleMenuClick}
      />
    </Sider>
  );
};

export default Sidebar;
