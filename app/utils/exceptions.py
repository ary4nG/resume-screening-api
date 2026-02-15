"""
Custom exception classes for the application.
"""


class ResumeAPIException(Exception):
    """Base exception for Resume API."""
    pass


class AuthenticationError(ResumeAPIException):
    """Raised when authentication fails."""
    pass


class AuthorizationError(ResumeAPIException):
    """Raised when user lacks required permissions."""
    pass


class FileParsingError(ResumeAPIException):
    """Raised when file parsing fails."""
    pass


class InvalidFileTypeError(ResumeAPIException):
    """Raised when uploaded file type is not allowed."""
    pass


class FileTooLargeError(ResumeAPIException):
    """Raised when uploaded file exceeds size limit."""
    pass


class ResourceNotFoundError(ResumeAPIException):
    """Raised when requested resource doesn't exist."""
    pass


class MLModelError(ResumeAPIException):
    """Raised when ML model prediction fails."""
    pass
