import React, { useEffect, useState } from 'react';
import { Card, Typography, message, Button, Space, Tree, Spin } from 'antd';
import { useNavigate, useParams } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { roleApi, menuApi } from '../../api/user';

const { Title, Text } = Typography;

interface ApiMenuItem {
  code: string;
  name_en: string;
  name_zh: string;
  path: string;
  icon?: string;
  parent_code?: string;
}

interface TreeNode {
  title: string;
  key: string;
  children?: TreeNode[];
}

const MenuPermissions: React.FC = () => {
  const { t } = useTranslation(['user', 'common']);
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const [loading, setLoading] = useState(false);
  const [submitLoading, setSubmitLoading] = useState(false);
  const [treeData, setTreeData] = useState<TreeNode[]>([]);
  const [checkedKeys, setCheckedKeys] = useState<string[]>([]);
  const [expandedKeys, setExpandedKeys] = useState<string[]>([]);
  const [roleName, setRoleName] = useState<string>('');

  useEffect(() => {
    loadData();
  }, [id]);

  const loadData = async () => {
    setLoading(true);
    try {
      // Detect language
      const language = localStorage.getItem('i18nextLng') || 'en';

      // Load menu tree
      const menuResponse = await menuApi.getTree() as any;
      const menus = menuResponse.menus || menuResponse.data?.menus || [];
      setTreeData(buildMenuTree(menus, language));

      // Expand all keys by default
      const allKeys = getAllKeys(menus);
      setExpandedKeys(allKeys);

      // Load role data to get current menu permissions
      if (id) {
        const roleResponse = await roleApi.get(Number(id)) as any;
        const role = roleResponse.data || roleResponse;
        setRoleName(role.name);
        setCheckedKeys(role.menus || role.menu_keys || []);
      }
    } catch (error) {
      console.error('Failed to load menu permissions:', error);
      message.error(t('role.menuPermissions.loadFailed'));
    } finally {
      setLoading(false);
    }
  };

  const buildMenuTree = (menus: ApiMenuItem[], language: string): TreeNode[] => {
    // Build a map for quick lookup
    const menuMap = new Map<string, TreeNode & { parent_code?: string }>();

    menus.forEach(menu => {
      menuMap.set(menu.code, {
        title: language === 'zh' ? menu.name_zh : menu.name_en,
        key: menu.code,
        children: [],
        parent_code: menu.parent_code || undefined,
      });
    });

    // Build tree structure
    const rootNodes: TreeNode[] = [];
    menuMap.forEach((node) => {
      if (node.parent_code) {
        const parent = menuMap.get(node.parent_code);
        if (parent && parent.children) {
          parent.children.push({ title: node.title, key: node.key, children: node.children?.length ? node.children : undefined });
        }
      } else {
        rootNodes.push({ title: node.title, key: node.key, children: node.children?.length ? node.children : undefined });
      }
    });

    return rootNodes;
  };

  const getAllKeys = (menus: ApiMenuItem[]): string[] => {
    return menus.map(m => m.code);
  };

  const handleCheck = (checked: any) => {
    // checked can be array or object with checked and halfChecked
    const checkedList = Array.isArray(checked) ? checked : checked.checked;
    setCheckedKeys(checkedList);
  };

  const handleSave = async () => {
    if (!id) return;

    setSubmitLoading(true);
    try {
      await roleApi.updateMenus(Number(id), { menu_codes: checkedKeys } as any);
      message.success(t('role.menuPermissions.updateSuccess'));
      navigate('/roles');
    } catch (error: any) {
      console.error('Failed to update menu permissions:', error);
      const errorMsg = error?.response?.data?.message || t('role.menuPermissions.updateFailed');
      message.error(errorMsg);
    } finally {
      setSubmitLoading(false);
    }
  };

  const handleCancel = () => {
    navigate('/roles');
  };

  return (
    <div style={{ padding: 24 }}>
      {/* Page Header */}
      <div style={{ marginBottom: 24 }}>
        <Title level={4} style={{ marginBottom: 8, marginTop: 0 }}>
          {t('role.menuPermissions.title')}
        </Title>
        <Text type="secondary">
          {t('role.menuPermissions.description', { roleName: t(`common:role.${roleName}`) })}
        </Text>
      </div>

      <Card>
        <Spin spinning={loading}>
          <div style={{ minHeight: 400 }}>
            <Tree
              checkable
              defaultExpandAll
              expandedKeys={expandedKeys}
              onExpand={(keys) => setExpandedKeys(keys as string[])}
              checkedKeys={checkedKeys}
              onCheck={handleCheck}
              treeData={treeData}
            />
          </div>

          <div style={{ marginTop: 24 }}>
            <Space>
              <Button
                type="primary"
                onClick={handleSave}
                loading={submitLoading}
                disabled={loading}
              >
                {t('common:buttons.save')}
              </Button>
              <Button onClick={handleCancel}>
                {t('common:buttons.cancel')}
              </Button>
            </Space>
          </div>
        </Spin>
      </Card>
    </div>
  );
};

export default MenuPermissions;
