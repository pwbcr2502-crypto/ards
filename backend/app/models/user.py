from sqlalchemy import Column, Integer, String, Boolean, Table, ForeignKey, Enum
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin
import enum

class RoleType(str, enum.Enum):
    ADMIN = "admin"
    REVIEWER = "reviewer"
    OPERATOR = "operator"
    EXECUTOR = "executor"

# Association table for many-to-many relationship
user_roles = Table(
    'user_roles',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('role_id', Integer, ForeignKey('roles.id'), primary_key=True)
)

class User(Base, TimestampMixin):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)

    # Relationships
    roles = relationship("Role", secondary=user_roles, back_populates="users")

    def has_role(self, role_type: RoleType) -> bool:
        """Check if user has a specific role."""
        return any(role.name == role_type for role in self.roles)

    @property
    def is_reviewer(self) -> bool:
        """Check if user has reviewer or admin role."""
        return self.has_role(RoleType.REVIEWER) or self.has_role(RoleType.ADMIN)

    @property
    def is_admin(self) -> bool:
        """Check if user has admin role."""
        return self.has_role(RoleType.ADMIN)

    @property
    def is_executor(self) -> bool:
        """Check if user has executor or higher role (can execute tasks)."""
        return (self.has_role(RoleType.EXECUTOR) or
                self.has_role(RoleType.OPERATOR) or
                self.has_role(RoleType.REVIEWER) or
                self.has_role(RoleType.ADMIN))

    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', email='{self.email}')>"


class Role(Base, TimestampMixin):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(20), unique=True, nullable=False)
    description = Column(String(255), nullable=True)

    # Relationships
    users = relationship("User", secondary=user_roles, back_populates="roles")
    menus = relationship("RoleMenu", back_populates="role", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Role(id={self.id}, name='{self.name}')>"
