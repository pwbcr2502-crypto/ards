class ARDSException(Exception):
    """Base exception for ARDS application"""
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class ValidationError(ARDSException):
    """Validation error exception"""
    def __init__(self, message: str):
        super().__init__(message, status_code=400)


class AuthenticationError(ARDSException):
    """Authentication error exception"""
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, status_code=401)


class AuthorizationError(ARDSException):
    """Authorization error exception"""
    def __init__(self, message: str = "Insufficient permissions"):
        super().__init__(message, status_code=403)


class ResourceNotFoundError(ARDSException):
    """Resource not found exception"""
    def __init__(self, resource: str, resource_id: int = None):
        message = f"{resource} not found"
        if resource_id:
            message += f" (id: {resource_id})"
        super().__init__(message, status_code=404)


class DatabaseConnectionError(ARDSException):
    """Database connection error exception"""
    def __init__(self, message: str = "Failed to connect to database"):
        super().__init__(message, status_code=503)


class QueryExecutionError(ARDSException):
    """Query execution error exception"""
    def __init__(self, message: str):
        super().__init__(message, status_code=500)


class SQLValidationError(ValidationError):
    """SQL validation error exception"""
    def __init__(self, message: str):
        super().__init__(f"SQL validation failed: {message}")


class EncryptionError(ARDSException):
    """Encryption/Decryption error exception"""
    def __init__(self, message: str = "Encryption/Decryption failed"):
        super().__init__(message, status_code=500)
