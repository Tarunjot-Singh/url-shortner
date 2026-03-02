"""Application Custom Exceptions."""


class AppException(Exception):
    """Base application exception."""
    
    def __init__(
        self,
        message: str,
        status_code: int = 500,
        error_code: str = "INTERNAL_ERROR",
    ):
        """Initialize exception."""
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(message)


class ValidationException(AppException):
    """Validation error exception."""
    
    def __init__(self, message: str, error_code: str = "VALIDATION_ERROR"):
        super().__init__(message, status_code=422, error_code=error_code)


class NotFoundException(AppException):
    """Resource not found exception."""
    
    def __init__(self, message: str, error_code: str = "NOT_FOUND"):
        super().__init__(message, status_code=404, error_code=error_code)


class ConflictException(AppException):
    """Resource conflict exception."""
    
    def __init__(self, message: str, error_code: str = "CONFLICT"):
        super().__init__(message, status_code=409, error_code=error_code)


class UnauthorizedException(AppException):
    """Unauthorized exception."""
    
    def __init__(self, message: str = "Unauthorized", error_code: str = "UNAUTHORIZED"):
        super().__init__(message, status_code=401, error_code=error_code)


class ForbiddenException(AppException):
    """Forbidden exception."""
    
    def __init__(self, message: str = "Forbidden", error_code: str = "FORBIDDEN"):
        super().__init__(message, status_code=403, error_code=error_code)
