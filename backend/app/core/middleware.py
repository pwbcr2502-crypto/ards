"""
自定义中间件
"""
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from app.i18n import set_locale

class I18nMiddleware(BaseHTTPMiddleware):
    """
    国际化中间件
    从请求头 Accept-Language 中提取语言设置
    """
    async def dispatch(self, request: Request, call_next):
        # 从请求头获取语言设置，默认为中文
        accept_language = request.headers.get("Accept-Language", "zh")

        # 简单解析 Accept-Language (例如: "en-US,en;q=0.9,zh;q=0.8")
        # 取第一个语言代码的前两位
        locale = accept_language.split(',')[0].split('-')[0].lower()

        # 仅支持 en 和 zh，其他默认为 zh
        if locale not in ['en', 'zh']:
            locale = 'zh'

        # 设置当前请求的语言
        set_locale(locale)

        response = await call_next(request)
        return response
