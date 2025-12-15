from sqlalchemy import Column, Integer, String, Text, Boolean, Enum, DateTime
from app.models.base import Base, TimestampMixin
import enum

class DatabaseType(str, enum.Enum):
    MYSQL = "mysql"
    POSTGRESQL = "postgresql"
    ORACLE = "oracle"
    SQLSERVER = "sqlserver"

class DataSource(Base, TimestampMixin):
    __tablename__ = "datasources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    type = Column(Enum(DatabaseType), nullable=False)
    host = Column(String(255), nullable=False)
    port = Column(Integer, nullable=False)
    database = Column(String(100), nullable=False)
    username = Column(String(100), nullable=False)
    password_encrypted = Column(Text, nullable=False)  # AES-256-GCM encrypted
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    connection_status = Column(String(20), nullable=True)  # 'available' or 'unavailable'
    last_tested_at = Column(DateTime, nullable=True)
    created_by = Column(Integer, nullable=True)
    updated_by = Column(Integer, nullable=True)

    def __repr__(self):
        return f"<DataSource(id={self.id}, name='{self.name}', type='{self.type}')>"
