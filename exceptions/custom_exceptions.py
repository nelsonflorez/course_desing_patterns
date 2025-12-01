"""
Custom exceptions for the application.
Provides specific error types for better error handling.
"""


class BaseApplicationException(Exception):
    """Base exception for all application-specific exceptions."""
    
    def __init__(self, message: str, error_code: str = None):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class AuthenticationError(BaseApplicationException):
    """Raised when authentication fails."""
    
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, "AUTH_ERROR")


class AuthorizationError(BaseApplicationException):
    """Raised when authorization fails."""
    
    def __init__(self, message: str = "Authorization failed"):
        super().__init__(message, "AUTHZ_ERROR")


class ValidationError(BaseApplicationException):
    """Raised when data validation fails."""
    
    def __init__(self, message: str = "Validation failed"):
        super().__init__(message, "VALIDATION_ERROR")


class NotFoundError(BaseApplicationException):
    """Raised when a requested resource is not found."""
    
    def __init__(self, message: str = "Resource not found"):
        super().__init__(message, "NOT_FOUND")


class ConflictError(BaseApplicationException):
    """Raised when there's a conflict with the current state."""
    
    def __init__(self, message: str = "Conflict with current state"):
        super().__init__(message, "CONFLICT")


class DatabaseError(BaseApplicationException):
    """Raised when database operations fail."""
    
    def __init__(self, message: str = "Database operation failed"):
        super().__init__(message, "DATABASE_ERROR")


class ConfigurationError(BaseApplicationException):
    """Raised when configuration is invalid."""
    
    def __init__(self, message: str = "Configuration error"):
        super().__init__(message, "CONFIG_ERROR")