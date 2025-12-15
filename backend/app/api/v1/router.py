"""API v1 router aggregation."""
from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.datasources import router as datasources_router
from app.api.v1.scripts import router as scripts_router
from app.api.v1.tasks import router as tasks_router
from app.api.v1.executions import router as executions_router
from app.api.v1.settings import router as settings_router
from app.api.v1.recipients import router as recipients_router
from app.api.v1.recipient_groups import router as recipient_groups_router
from app.api.v1.mail_templates import router as mail_templates_router
from app.api.v1.mail_senders import router as mail_senders_router
from app.api.v1.review import router as review_router
from app.api.v1.users import router as users_router
from app.api.v1.roles import router as roles_router
from app.api.v1.menus import router as menus_router

api_router = APIRouter(prefix="/api/v1")

# Include all routers
api_router.include_router(auth_router)
api_router.include_router(datasources_router)
api_router.include_router(scripts_router)
api_router.include_router(tasks_router)
api_router.include_router(executions_router)
api_router.include_router(settings_router)
api_router.include_router(recipients_router)
api_router.include_router(recipient_groups_router)
api_router.include_router(mail_templates_router)
api_router.include_router(mail_senders_router)
api_router.include_router(review_router)
api_router.include_router(users_router)
api_router.include_router(roles_router)
api_router.include_router(menus_router)
