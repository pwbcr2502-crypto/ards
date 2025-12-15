"""Data Source API endpoints."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.api.deps import get_db, get_current_user, require_operator
from app.models.user import User
from app.models.datasource import DataSource, DatabaseType
from app.schemas.datasource import (
    DataSourceCreate, DataSourceUpdate, DataSourceResponse, DataSourceList,
    DataSourceTestRequest, DataSourceTestByIdRequest
)
from app.core.security import encrypt_password, decrypt_password
from app.executor.database_executor import DatabaseExecutor
from app.i18n import t

router = APIRouter(prefix="/datasources", tags=["Data Sources"])


@router.get("/", response_model=DataSourceList)
async def list_datasources(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    db_type: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all data sources with pagination and filters."""
    query = select(DataSource)

    if status is not None:
        is_active = status.lower() == "active"
        query = query.where(DataSource.is_active == is_active)

    if db_type:
        query = query.where(DataSource.type == db_type)

    if search:
        query = query.where(DataSource.name.ilike(f"%{search}%"))

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Get paginated results
    skip = (page - 1) * page_size
    query = query.offset(skip).limit(page_size).order_by(DataSource.created_at.desc())
    result = await db.execute(query)
    items = result.scalars().all()

    # Add has_password computed field to each item
    response_items = []
    for item in items:
        item_dict = DataSourceResponse.model_validate(item).model_dump()
        item_dict['has_password'] = bool(item.password_encrypted)
        response_items.append(DataSourceResponse(**item_dict))

    return DataSourceList(
        items=response_items,
        total=total or 0,
        page=page,
        page_size=page_size
    )


@router.get("/{id}", response_model=DataSourceResponse)
async def get_datasource(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific data source by ID."""
    result = await db.execute(select(DataSource).where(DataSource.id == id))
    datasource = result.scalar_one_or_none()

    if not datasource:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('datasource.not_found')
        )

    # Add has_password computed field
    response_dict = DataSourceResponse.model_validate(datasource).model_dump()
    response_dict['has_password'] = bool(datasource.password_encrypted)

    return DataSourceResponse(**response_dict)


@router.post("/", response_model=DataSourceResponse, status_code=status.HTTP_201_CREATED)
async def create_datasource(
    data: DataSourceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """Create a new data source."""
    # Check name uniqueness
    result = await db.execute(
        select(DataSource).where(DataSource.name == data.name)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('datasource.name_exists')
        )

    # Encrypt password
    encrypted_password = encrypt_password(data.password)

    datasource = DataSource(
        name=data.name,
        type=data.type,
        host=data.host,
        port=data.port,
        database=data.database,
        username=data.username,
        password_encrypted=encrypted_password,
        description=data.description,
        is_active=data.is_active,
        created_by=current_user.id,
        updated_by=current_user.id
    )

    db.add(datasource)
    await db.commit()
    await db.refresh(datasource)

    # Add has_password computed field
    response_dict = DataSourceResponse.model_validate(datasource).model_dump()
    response_dict['has_password'] = bool(datasource.password_encrypted)

    return DataSourceResponse(**response_dict)


@router.put("/{id}", response_model=DataSourceResponse)
async def update_datasource(
    id: int,
    data: DataSourceUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """Update a data source."""
    result = await db.execute(select(DataSource).where(DataSource.id == id))
    datasource = result.scalar_one_or_none()

    if not datasource:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('datasource.not_found')
        )

    update_data = data.model_dump(exclude_unset=True)

    # Handle password encryption
    if "password" in update_data:
        update_data["password_encrypted"] = encrypt_password(update_data.pop("password"))

    for field, value in update_data.items():
        setattr(datasource, field, value)

    datasource.updated_by = current_user.id
    await db.commit()
    await db.refresh(datasource)

    # Add has_password computed field
    response_dict = DataSourceResponse.model_validate(datasource).model_dump()
    response_dict['has_password'] = bool(datasource.password_encrypted)

    return DataSourceResponse(**response_dict)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_datasource(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """Delete a data source."""
    result = await db.execute(select(DataSource).where(DataSource.id == id))
    datasource = result.scalar_one_or_none()

    if not datasource:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('datasource.not_found')
        )

    await db.delete(datasource)
    await db.commit()


@router.post("/test-connection")
async def test_unsaved_connection(
    data: DataSourceTestRequest,
    current_user: User = Depends(get_current_user)
):
    """Test database connection without saving datasource."""
    import time
    start_time = time.time()

    try:
        executor = DatabaseExecutor(
            db_type=data.type,
            host=data.host,
            port=data.port,
            database=data.database,
            username=data.username,
            password=data.password
        )
        success = await executor.test_connection()
        latency = (time.time() - start_time) * 1000

        return {
            "success": True,
            "message": t('database.connection_success'),
            "latency_ms": round(latency, 2),
            "connection_status": "available"
        }
    except Exception as e:
        latency = (time.time() - start_time) * 1000
        return {
            "success": False,
            "message": str(e),
            "latency_ms": round(latency, 2),
            "connection_status": "unavailable"
        }


@router.post("/{id}/test")
async def test_connection(
    id: int,
    data: Optional[DataSourceTestByIdRequest] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Test data source connection with optional new password."""
    from datetime import datetime

    result = await db.execute(select(DataSource).where(DataSource.id == id))
    datasource = result.scalar_one_or_none()

    if not datasource:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('datasource.not_found')
        )

    import time

    # Use provided password if available and not masked, otherwise use stored password
    if data and data.password and data.password != '••••••••':
        password = data.password
    else:
        password = decrypt_password(datasource.password_encrypted)

    start_time = time.time()
    try:
        executor = DatabaseExecutor(
            db_type=datasource.type,
            host=datasource.host,
            port=datasource.port,
            database=datasource.database,
            username=datasource.username,
            password=password
        )
        await executor.test_connection()
        success = True
        message = t('database.connection_success')
    except Exception as e:
        success = False
        message = str(e)  # Error is already translated in database_executor.py
    latency = round((time.time() - start_time) * 1000, 2)

    # Update connection status and last_tested_at in database
    datasource.connection_status = "available" if success else "unavailable"
    datasource.last_tested_at = datetime.now()
    await db.commit()
    await db.refresh(datasource)

    return {
        "success": success,
        "message": message,
        "latency_ms": latency,
        "connection_status": datasource.connection_status
    }
