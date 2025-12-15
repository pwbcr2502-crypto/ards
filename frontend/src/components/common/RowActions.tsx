import React from 'react';
import { Space, Button, Tooltip, Popconfirm } from 'antd';
import { useTranslation } from 'react-i18next';

export interface ActionItem {
    key: string;
    icon: React.ReactNode;
    label: string;
    onClick?: () => void;
    danger?: boolean;
    confirm?: boolean; // Whether to show Popconfirm
    confirmTitle?: string;
    confirmDesc?: string;
    disabled?: boolean;
    disabledReason?: string;
    visible?: boolean; // Defaults to true
}

interface RowActionsProps {
    actions: ActionItem[];
    maxCount?: number; // Optional: for 'More' dropdown in future
}

const RowActions: React.FC<RowActionsProps> = ({ actions }) => {
    const { t } = useTranslation('common');

    const visibleActions = actions.filter(a => a.visible !== false);

    return (
        <Space size={4}>
            {visibleActions.map((action) => {
                // Base button
                const button = (
                    <Button
                        type="text"
                        size="small"
                        shape="circle"
                        icon={action.icon}
                        danger={action.danger}
                        disabled={action.disabled}
                        onClick={action.confirm ? undefined : action.onClick}
                        style={!action.danger && !action.disabled ? { color: '#1890ff' } : undefined}
                    // Specific overrides for commonly used colors if needed, but danger handles red.
                    // For purely visual consistency, we might want custom colors per action type,
                    // but standard Ant Blue/Red is usually enough.
                    // Let's stick to standard behavior: danger=red, others=default(grey)->blue on hover.
                    // BUT requirements say "Eye Icon: Light Blue" etc.
                    // Let's apply a default blue color for non-danger primary actions if desired,
                    // or stick to the "Action Column" implementation we did earlier where we set specific colors.
                    // For now, let's keep it simple: generic class or inline style.
                    // Requirement 6.1: "Default color: neutral (#6B7280), hover color".
                    // However, previous tasks explicitly asked for "Light Blue" for eye, etc.
                    // To maintain consistency with recent changes, let's implement the specific colors request:
                    // Eye/Edit/Play/Copy -> Blue
                    // Delete -> Red (Danger)
                    // Let's use a helper to determine color if not danger.
                    />
                );

                // Determine specific style overrides based on key or icon if needed, 
                // OR rely on the passed-in props. 
                // The implementation plan says: "Standardize ... Icons + Light Tooltips".
                // Let's refine the Button style to match the "Task Review" implementation:
                // Eye (View): #40a9ff
                // Play (Run), Edit, Copy: #1890ff (Primary Blue)
                // Request Delete: #faad14 (Warning)

                let buttonStyle: React.CSSProperties | undefined = undefined;
                if (!action.disabled && !action.danger) {
                    if (action.key === 'view') buttonStyle = { color: '#40a9ff' }; // Light Blue
                    else if (['edit', 'run', 'copy', 'retry'].includes(action.key)) buttonStyle = { color: '#1890ff' }; // Primary Blue
                    else if (action.key === 'request_delete') buttonStyle = { color: '#faad14' }; // Warning
                }

                const styledButton = React.cloneElement(button as React.ReactElement, { style: { ...buttonStyle, ...button.props.style } });

                // Tooltip wrapper (Light theme)
                const tooltipTitle = action.disabled && action.disabledReason ? action.disabledReason : action.label;

                const withTooltip = (
                    <Tooltip
                        key={action.key}
                        title={tooltipTitle}
                        color="#fff"
                        overlayInnerStyle={{ color: 'rgba(0, 0, 0, 0.88)' }}
                        overlayClassName="ards-tooltip-light" // Use global class if CSS added, or inline styles work too
                    >
                        {/* If disabled, Button generally doesn't trigger mouse events in some versions of Antd, 
                 but standard Button usually works with Tooltip if wrapped. 
                 If Popconfirm is needed, it wraps the button. 
             */}
                        {action.confirm && !action.disabled ? (
                            <Popconfirm
                                title={action.confirmTitle || t('common.confirmAction')}
                                description={action.confirmDesc}
                                onConfirm={action.onClick}
                                okText={t('common.confirm')}
                                cancelText={t('common.cancel')}
                                okButtonProps={{ danger: action.danger }}
                            >
                                {styledButton}
                            </Popconfirm>
                        ) : (
                            styledButton
                        )}
                    </Tooltip>
                );

                return withTooltip;
            })}
        </Space>
    );
};

export default RowActions;
