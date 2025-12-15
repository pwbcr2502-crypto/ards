"""
国际化 (i18n) 模块
支持中英文切换
"""
import json
import os
from pathlib import Path
from contextvars import ContextVar
from typing import Dict, Any

# 当前语言的上下文变量 (线程安全)
current_locale: ContextVar[str] = ContextVar('current_locale', default='zh')

# 翻译字典缓存
_translations: Dict[str, Dict[str, Any]] = {}

# 加载翻译文件
def load_translations():
    """加载所有语言的翻译文件"""
    global _translations
    locales_dir = Path(__file__).parent / "locales"

    for locale_file in locales_dir.glob("*.json"):
        locale = locale_file.stem  # 文件名不含扩展名 (en, zh)
        with open(locale_file, 'r', encoding='utf-8') as f:
            _translations[locale] = json.load(f)

# 初始化时加载翻译
load_translations()

def set_locale(locale: str):
    """设置当前请求的语言"""
    if locale in _translations:
        current_locale.set(locale)

def get_locale() -> str:
    """获取当前语言"""
    return current_locale.get()

def t(key: str, **kwargs) -> str:
    """
    翻译函数

    Args:
        key: 翻译键，支持点分隔的嵌套路径 (例如: 'errors.invalid_credentials')
        **kwargs: 用于格式化字符串的变量

    Returns:
        翻译后的文本

    Example:
        t('errors.field_required', field='用户名')
        t('database.connection_success')
    """
    locale = get_locale()
    translations = _translations.get(locale, _translations.get('zh', {}))

    # 支持嵌套键 (例如: 'errors.invalid_credentials')
    keys = key.split('.')
    value = translations
    for k in keys:
        if isinstance(value, dict):
            value = value.get(k)
        else:
            value = None
            break

    # 如果找不到翻译，返回键本身
    if value is None:
        return key

    # 如果有格式化参数，进行字符串格式化
    if kwargs:
        try:
            return value.format(**kwargs)
        except (KeyError, ValueError):
            return value

    return value
