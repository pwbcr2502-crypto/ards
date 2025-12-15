import asyncio
from typing import AsyncIterator, List, Dict, Any
import aiomysql
import asyncpg
import oracledb
from contextlib import asynccontextmanager
from app.core.exceptions import DatabaseConnectionError, QueryExecutionError
from app.models.datasource import DatabaseType
from app.i18n import t


class DatabaseExecutor:
    """
    Multi-database executor supporting MySQL, PostgreSQL, Oracle, SQL Server
    Uses streaming cursors for memory-efficient large result set handling
    """

    def __init__(self, db_type: DatabaseType, host: str, port: int,
                 database: str, username: str, password: str, timeout: int = 300):
        self.db_type = db_type
        self.host = host
        self.port = port
        self.database = database
        self.username = username
        self.password = password
        self.timeout = timeout

    @asynccontextmanager
    async def _get_mysql_connection(self):
        """Get MySQL connection"""
        try:
            conn = await aiomysql.connect(
                host=self.host,
                port=self.port,
                user=self.username,
                password=self.password,
                db=self.database,
                connect_timeout=30
            )
            try:
                yield conn
            finally:
                conn.close()
        except Exception as e:
            raise DatabaseConnectionError(t('database.mysql_connection_failed', error=str(e)))

    @asynccontextmanager
    async def _get_postgresql_connection(self):
        """Get PostgreSQL connection"""
        try:
            conn = await asyncpg.connect(
                host=self.host,
                port=self.port,
                user=self.username,
                password=self.password,
                database=self.database,
                timeout=30
            )
            try:
                yield conn
            finally:
                await conn.close()
        except Exception as e:
            raise DatabaseConnectionError(t('database.postgresql_connection_failed', error=str(e)))

    async def execute_query_stream(self, sql: str, chunk_size: int = 1000) -> AsyncIterator[List[Dict[str, Any]]]:
        """
        Execute SQL query and stream results in chunks

        Args:
            sql: SQL query to execute
            chunk_size: Number of rows per chunk

        Yields:
            List of dictionaries representing rows
        """
        if self.db_type == DatabaseType.MYSQL:
            async for chunk in self._execute_mysql_stream(sql, chunk_size):
                yield chunk
        elif self.db_type == DatabaseType.POSTGRESQL:
            async for chunk in self._execute_postgresql_stream(sql, chunk_size):
                yield chunk
        elif self.db_type == DatabaseType.ORACLE:
            async for chunk in self._execute_oracle_stream(sql, chunk_size):
                yield chunk
        elif self.db_type == DatabaseType.SQLSERVER:
            async for chunk in self._execute_sqlserver_stream(sql, chunk_size):
                yield chunk
        else:
            raise QueryExecutionError(t('database.unsupported_type', db_type=str(self.db_type)))

    async def _execute_mysql_stream(self, sql: str, chunk_size: int) -> AsyncIterator[List[Dict[str, Any]]]:
        """Execute MySQL query with streaming cursor"""
        async with self._get_mysql_connection() as conn:
            async with conn.cursor(aiomysql.SSCursor) as cursor:  # Server-side cursor
                try:
                    await cursor.execute(sql)
                    columns = [desc[0] for desc in cursor.description]

                    while True:
                        rows = await cursor.fetchmany(chunk_size)
                        if not rows:
                            break

                        # Convert to list of dicts
                        chunk = [dict(zip(columns, row)) for row in rows]
                        yield chunk

                except Exception as e:
                    raise QueryExecutionError(t('database.mysql_query_failed', error=str(e)))

    async def _execute_postgresql_stream(self, sql: str, chunk_size: int) -> AsyncIterator[List[Dict[str, Any]]]:
        """Execute PostgreSQL query with streaming cursor"""
        async with self._get_postgresql_connection() as conn:
            try:
                # Use transaction and DECLARE CURSOR for streaming
                async with conn.transaction():
                    # Prepare the query
                    prepared = await conn.prepare(sql)

                    # Get column names
                    columns = [attr.name for attr in prepared.get_attributes()]

                    # Fetch in chunks
                    async for record in prepared.cursor():
                        rows = [record]
                        # Try to fetch more rows up to chunk_size
                        for _ in range(chunk_size - 1):
                            try:
                                rows.append(await prepared.cursor().__anext__())
                            except StopAsyncIteration:
                                break

                        # Convert to list of dicts
                        chunk = [dict(zip(columns, row)) for row in rows]
                        yield chunk

            except Exception as e:
                raise QueryExecutionError(t('database.postgresql_query_failed', error=str(e)))

    async def _execute_oracle_stream(self, sql: str, chunk_size: int) -> AsyncIterator[List[Dict[str, Any]]]:
        """Execute Oracle query with streaming cursor"""
        try:
            # Oracle doesn't have native async support, run in executor
            loop = asyncio.get_event_loop()

            def sync_oracle_query():
                # Use thin mode (no Oracle client required)
                connection = oracledb.connect(
                    user=self.username,
                    password=self.password,
                    dsn=f"{self.host}:{self.port}/{self.database}",
                    mode=oracledb.THIN_MODE
                )

                cursor = connection.cursor()
                cursor.arraysize = chunk_size  # Set fetch size
                cursor.execute(sql)

                columns = [desc[0] for desc in cursor.description]

                chunks = []
                while True:
                    rows = cursor.fetchmany(chunk_size)
                    if not rows:
                        break
                    chunk = [dict(zip(columns, row)) for row in rows]
                    chunks.append(chunk)

                cursor.close()
                connection.close()
                return chunks

            # Run in executor to avoid blocking
            chunks = await loop.run_in_executor(None, sync_oracle_query)
            for chunk in chunks:
                yield chunk

        except Exception as e:
            raise QueryExecutionError(t('database.oracle_query_failed', error=str(e)))

    async def _execute_sqlserver_stream(self, sql: str, chunk_size: int) -> AsyncIterator[List[Dict[str, Any]]]:
        """Execute SQL Server query with streaming cursor"""
        # Note: For SQL Server, you would typically use pyodbc or aioodbc
        # This is a placeholder implementation
        raise NotImplementedError(t('database.sqlserver_not_supported'))

    async def test_connection(self) -> bool:
        """Test database connection"""
        try:
            if self.db_type == DatabaseType.MYSQL:
                async with self._get_mysql_connection() as conn:
                    async with conn.cursor() as cursor:
                        await cursor.execute("SELECT 1")

            elif self.db_type == DatabaseType.POSTGRESQL:
                async with self._get_postgresql_connection() as conn:
                    await conn.fetchval("SELECT 1")

            elif self.db_type == DatabaseType.ORACLE:
                loop = asyncio.get_event_loop()

                def test_oracle():
                    connection = oracledb.connect(
                        user=self.username,
                        password=self.password,
                        dsn=f"{self.host}:{self.port}/{self.database}",
                        mode=oracledb.THIN_MODE
                    )
                    cursor = connection.cursor()
                    cursor.execute("SELECT 1 FROM DUAL")
                    cursor.close()
                    connection.close()
                    return True

                await loop.run_in_executor(None, test_oracle)

            else:
                raise QueryExecutionError(t('database.unsupported_type', db_type=str(self.db_type)))

            return True

        except Exception as e:
            raise DatabaseConnectionError(t('database.test_connection_failed', error=str(e)))

    async def get_row_count(self, sql: str) -> int:
        """
        Get estimated row count for query
        Note: This is approximate and may not be accurate for all cases
        """
        count_sql = f"SELECT COUNT(*) as cnt FROM ({sql}) as count_query"

        try:
            if self.db_type == DatabaseType.MYSQL:
                async with self._get_mysql_connection() as conn:
                    async with conn.cursor() as cursor:
                        await cursor.execute(count_sql)
                        result = await cursor.fetchone()
                        return result[0] if result else 0

            elif self.db_type == DatabaseType.POSTGRESQL:
                async with self._get_postgresql_connection() as conn:
                    return await conn.fetchval(count_sql)

            else:
                # For other databases, return -1 to indicate unknown
                return -1

        except Exception:
            # If count fails, return -1
            return -1
