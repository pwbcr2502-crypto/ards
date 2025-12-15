"""Role Menu Permission Model."""
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin


class RoleMenu(Base, TimestampMixin):
    """Role menu permission mapping table.

    This table stores which menu items each role has access to.
    Each record represents a permission granted to a specific role.
    """
    __tablename__ = "role_menus"

    id = Column(Integer, primary_key=True, index=True)
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="CASCADE"), nullable=False, index=True)
    menu_code = Column(String(50), nullable=False, index=True, comment="Menu code like 'dashboard', 'datasources', etc.")

    # Relationships
    role = relationship("Role", back_populates="menus")

    def __repr__(self):
        return f"<RoleMenu(id={self.id}, role_id={self.role_id}, menu_code='{self.menu_code}')>"
