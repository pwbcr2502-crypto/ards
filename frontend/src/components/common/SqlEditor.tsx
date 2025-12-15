import React, { useState, useEffect, Suspense, lazy } from 'react';
import { Button, Space, Modal, Tooltip, theme, Spin } from 'antd';
import {
    FormatPainterOutlined,
    ExpandOutlined,
    BulbOutlined,
    BulbFilled,
    LoadingOutlined,
} from '@ant-design/icons';
import { format } from 'sql-formatter';

// Lazy load Monaco Editor for better initial page load performance
const Editor = lazy(() => import('@monaco-editor/react'));

interface SqlEditorProps {
    value: string;
    onChange?: (value: string | undefined) => void;
    height?: string;
    readOnly?: boolean;
}

const SqlEditor: React.FC<SqlEditorProps> = ({
    value,
    onChange,
    height = '360px',
    readOnly = false,
}) => {
    const [editorTheme, setEditorTheme] = useState<'vs-light' | 'vs-dark'>('vs-light');
    const [isModalVisible, setIsModalVisible] = useState(false);
    const [internalValue, setInternalValue] = useState(value);
    const { token } = theme.useToken();

    useEffect(() => {
        setInternalValue(value);
    }, [value]);

    const handleFormat = () => {
        try {
            const formatted = format(internalValue, {
                language: 'sql',
                keywordCase: 'upper',
            });
            setInternalValue(formatted);
            onChange?.(formatted);
        } catch (error) {
            console.error('SQL formatting failed:', error);
        }
    };

    const toggleTheme = () => {
        setEditorTheme(prev => prev === 'vs-light' ? 'vs-dark' : 'vs-light');
    };

    const handleChange = (val: string | undefined) => {
        setInternalValue(val || '');
        onChange?.(val);
    };

    const Toolbar = ({ fullScreen = false }: { fullScreen?: boolean }) => (
        <div style={{
            display: 'flex',
            justifyContent: 'flex-end',
            marginBottom: 8,
            gap: 8,
            padding: '4px 0',
            borderBottom: `1px solid ${token.colorBorderSecondary}`
        }}>
            <Space>
                <Tooltip title={editorTheme === 'vs-light' ? "Switch to Dark Theme" : "Switch to Light Theme"} color="#fff" overlayInnerStyle={{ color: '#000' }}>
                    <Button
                        type="text"
                        icon={editorTheme === 'vs-light' ? <BulbOutlined /> : <BulbFilled />}
                        onClick={toggleTheme}
                        size="small"
                    >
                        {editorTheme === 'vs-light' ? "Dark" : "Light"}
                    </Button>
                </Tooltip>

                <Tooltip title="Format SQL" color="#fff" overlayInnerStyle={{ color: '#000' }}>
                    <Button
                        type="text"
                        icon={<FormatPainterOutlined />}
                        onClick={handleFormat}
                        disabled={readOnly}
                        size="small"
                    >
                        Format
                    </Button>
                </Tooltip>

                {!fullScreen && (
                    <Tooltip title="Expand Editor" color="#fff" overlayInnerStyle={{ color: '#000' }}>
                        <Button
                            type="text"
                            icon={<ExpandOutlined />}
                            onClick={() => setIsModalVisible(true)}
                            size="small"
                        >
                            Expand
                        </Button>
                    </Tooltip>
                )}
            </Space>
        </div>
    );

    // Loading fallback component for Monaco Editor
    const EditorLoading = (
        <div style={{
            height: height,
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'center',
            background: token.colorBgContainer,
        }}>
            <Spin indicator={<LoadingOutlined style={{ fontSize: 24 }} spin />} tip="Loading..." />
        </div>
    );

    // Common editor options for performance optimization
    const baseEditorOptions = {
        fontSize: 14,
        readOnly: readOnly,
        scrollBeyondLastLine: false,
        automaticLayout: true,       // Auto resize on container change
        renderWhitespace: 'none' as const,    // Reduce rendering overhead
        folding: false,              // Disable folding for faster render
        lineNumbersMinChars: 3,      // Reduce line number width
        wordWrap: 'on' as const,     // Enable word wrap
        quickSuggestions: false,     // Disable auto-suggestions for performance
        renderLineHighlight: 'line' as const,
    };

    return (
        <>
            <div style={{ border: `1px solid ${token.colorBorder}`, borderRadius: token.borderRadius, padding: 8 }}>
                <Toolbar />
                <Suspense fallback={EditorLoading}>
                    <Editor
                        height={height}
                        defaultLanguage="sql"
                        value={internalValue}
                        theme={editorTheme}
                        onChange={handleChange}
                        options={{
                            ...baseEditorOptions,
                            minimap: { enabled: false },
                        }}
                        loading={EditorLoading}
                    />
                </Suspense>
            </div>

            <Modal
                title={
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginRight: 32 }}>
                        <span>SQL Editor</span>
                        <Space>
                            <Tooltip title={editorTheme === 'vs-light' ? "Switch to Dark Theme" : "Switch to Light Theme"} color="#fff" overlayInnerStyle={{ color: '#000' }}>
                                <Button
                                    type="text"
                                    icon={editorTheme === 'vs-light' ? <BulbOutlined /> : <BulbFilled />}
                                    onClick={toggleTheme}
                                />
                            </Tooltip>
                            <Tooltip title="Format SQL" color="#fff" overlayInnerStyle={{ color: '#000' }}>
                                <Button
                                    type="text"
                                    icon={<FormatPainterOutlined />}
                                    onClick={handleFormat}
                                    disabled={readOnly}
                                >
                                    Format
                                </Button>
                            </Tooltip>
                        </Space>
                    </div>
                }
                open={isModalVisible}
                onCancel={() => setIsModalVisible(false)}
                footer={null}
                width="80%"
                style={{ top: 20 }}
                styles={{ body: { padding: 0 } }}
                destroyOnClose
            >
                <Suspense fallback={<div style={{ height: '80vh', display: 'flex', justifyContent: 'center', alignItems: 'center' }}><Spin size="large" /></div>}>
                    <Editor
                        height="80vh"
                        defaultLanguage="sql"
                        value={internalValue}
                        theme={editorTheme}
                        onChange={handleChange}
                        options={{
                            ...baseEditorOptions,
                            minimap: { enabled: true },
                            folding: true,  // Enable folding in fullscreen mode
                        }}
                    />
                </Suspense>
            </Modal>
        </>
    );
};

export default SqlEditor;
