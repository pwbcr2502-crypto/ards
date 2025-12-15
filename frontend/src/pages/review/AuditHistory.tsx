import React, { useEffect, useState } from 'react';
import { Card, Table, Tag } from 'antd';
import { useTranslation } from 'react-i18next';
import dayjs from 'dayjs';
import PageHeader from '../../components/common/PageHeader';
import FilterBar from '../../components/common/FilterBar';
import { reviewApi } from '../../api/review';
import { ReviewLog } from '../../types/review';

const normalizeEnumValue = (value: unknown): string => {
    if (value === null || value === undefined) return '';
    const raw = String(value);
    const lastSegment = raw.includes('.') ? raw.split('.').pop() || raw : raw;
    return lastSegment.toLowerCase();
};

const AuditHistory: React.FC = () => {
    const { t } = useTranslation(['review', 'common']);
    const [loading, setLoading] = useState(false);
    const [logs, setLogs] = useState<ReviewLog[]>([]);
    const [total, setTotal] = useState(0);
    const [pagination, setPagination] = useState({ page: 1, page_size: 10 });
    const [filters, setFilters] = useState<{
        resource_type?: string;
        action?: string;
        actor_id?: number;
        start_date?: string;
        end_date?: string;
    }>({});
    const [actors, setActors] = useState<Array<{ id: number; username: string }>>([]);

    useEffect(() => {
        loadActors();
    }, []);

    useEffect(() => {
        loadData();
    }, [pagination, filters]);

    const loadActors = async () => {
        try {
            const response = await reviewApi.listActors() as any;
            setActors(response.items || []);
        } catch (error) {
            console.error('Failed to load review actors', error);
        }
    };

    const loadData = async () => {
        setLoading(true);
        try {
            const response = await reviewApi.listLogs({
                ...pagination,
                ...filters,
            }) as any;
            setLogs(response.items || []);
            setTotal(response.total || 0);
        } catch (error) {
            console.error('Failed to load review logs:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleSearch = (values: any) => {
        // Handle date range omitted for now as FilterBar doesn't support it
        setFilters(values);
        setPagination({ ...pagination, page: 1 });
    };

    const handleReset = () => {
        setFilters({});
        setPagination({ ...pagination, page: 1 });
    };

    const filterItems = [
        {
            name: 'resource_type',
            label: t('audit.filter.resourceType'),
            type: 'select' as const,
            options: [
                { label: t('resource.script'), value: 'script_version' },
                { label: t('resource.task'), value: 'task' },
            ],
            style: { width: 160 }, // Note: style prop might be ignored by FilterBar based on its definition, but passing it just in case or we can ignore it
        },
        {
            name: 'action',
            label: t('audit.filter.action'),
            type: 'select' as const,
            options: [
                { label: t('action.submit'), value: 'submit' },
                { label: t('action.approve'), value: 'approve' },
                { label: t('action.reject'), value: 'reject' },
                { label: t('action.request_delete'), value: 'request_delete' },
                { label: t('action.approve_delete'), value: 'approve_delete' },
            ],
            style: { width: 160 },
        },
        {
            name: 'actor_id',
            label: t('audit.filter.actor'),
            type: 'select' as const,
            options: actors.map((actor) => ({ label: actor.username, value: actor.id })),
        },
    ];

    const columns = [
        {
            title: t('audit.table.time'),
            dataIndex: 'created_at',
            key: 'created_at',
            width: 180,
            render: (text: string) => dayjs(text).format('YYYY-MM-DD HH:mm:ss'),
        },
        {
            title: t('audit.table.actor'),
            dataIndex: 'actor',
            key: 'actor',
            width: 150,
            render: (actor: any) => actor?.username || '-',
        },
        {
            title: t('audit.table.action'),
            dataIndex: 'action',
            key: 'action',
            width: 150,
            render: (action: string) => {
                const normalizedAction = normalizeEnumValue(action);
                let color = 'default';
                switch (normalizedAction) {
                    case 'approve':
                    case 'approve_delete':
                        color = 'success';
                        break;
                    case 'reject':
                        color = 'error';
                        break;
                    case 'submit':
                    case 'request_delete':
                        color = 'processing';
                        break;
                }
                const label = t(`action.${normalizedAction}`);
                return (
                    <Tag
                        color={color}
                        style={{
                            maxWidth: '100%',
                            overflow: 'hidden',
                            textOverflow: 'ellipsis',
                            whiteSpace: 'nowrap',
                        }}
                    >
                        {label.startsWith('action.') ? normalizedAction : label}
                    </Tag>
                );
            },
        },
        {
            title: t('audit.table.resourceType'),
            dataIndex: 'resource_type',
            key: 'resource_type',
            width: 120,
            render: (type: string) => {
                const normalizedType = normalizeEnumValue(type);
                if (normalizedType === 'script_version') return t('resource.script');
                if (normalizedType === 'task') return t('resource.task');
                return normalizedType || '-';
            },
        },
        {
            title: t('audit.table.resourceId'),
            dataIndex: 'resource_id',
            key: 'resource_id',
            width: 100,
        },
        {
            title: t('audit.table.comment'),
            dataIndex: 'comment',
            key: 'comment',
            ellipsis: true,
        },
        {
            title: t('audit.table.statusChange'),
            key: 'status',
            width: 200,
            render: (_: any, record: ReviewLog) => {
                if (!record.old_status && !record.new_status) return '-';
                return (
                    <span>
                        <Tag>{record.old_status || 'N/A'}</Tag>
                        →
                        <Tag>{record.new_status || 'N/A'}</Tag>
                    </span>
                );
            },
        },
    ];

    return (
        <div className="page-container">
            <PageHeader
                title={t('audit.title')}
                description={t('audit.description')}
            />

            <FilterBar filters={filterItems} onSearch={handleSearch} onReset={handleReset} />

            <Card>
                <Table
                    rowKey="id"
                    loading={loading}
                    columns={columns}
                    dataSource={logs}
                    tableLayout="fixed"
                    pagination={{
                        current: pagination.page,
                        pageSize: pagination.page_size,
                        total,
                        showSizeChanger: true,
                        showTotal: (totalItem) => t('common:pagination.total', { total: totalItem }),
                        onChange: (page, pageSize) => setPagination({ page, page_size: pageSize }),
                    }}
                />
            </Card>
        </div>
    );
};

export default AuditHistory;
