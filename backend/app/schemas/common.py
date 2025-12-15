from pydantic import BaseModel, Field
from typing import Generic, TypeVar, List, Optional, Any

T = TypeVar('T')


class Pagination(BaseModel):
    """Pagination parameters"""
    page: int = Field(default=1, ge=1, description="Page number")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page")

    @property
    def skip(self) -> int:
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        return self.page_size


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated response wrapper"""
    items: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int

    @classmethod
    def create(cls, items: List[T], total: int, pagination: Pagination):
        """Create paginated response from items and pagination"""
        total_pages = (total + pagination.page_size - 1) // pagination.page_size

        return cls(
            items=items,
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
            total_pages=total_pages
        )


class APIResponse(BaseModel, Generic[T]):
    """Standard API response wrapper"""
    success: bool
    message: Optional[str] = None
    data: Optional[T] = None
    error: Optional[str] = None

    @classmethod
    def success_response(cls, data: T = None, message: str = "Success"):
        """Create success response"""
        return cls(success=True, message=message, data=data)

    @classmethod
    def error_response(cls, error: str, message: str = "Error"):
        """Create error response"""
        return cls(success=False, message=message, error=error)
