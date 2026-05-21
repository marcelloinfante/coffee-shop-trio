"""Exception handling decorator for interactor methods.

Provides consistent error handling by catching exceptions and converting
them to appropriate HTTP responses.
"""

import traceback

from fastapi import HTTPException, status


def handle_http_exception(func):
    """Decorator to handle exceptions in interactor methods.
    
    Catches and handles exceptions that occur during interactor execution:
    - HTTPException: Re-raises as-is to preserve specific HTTP errors
    - Other exceptions: Converts to 400 Bad Request with generic message
    
    Args:
        func: The interactor method to wrap with exception handling.
        
    Returns:
        Wrapped function with exception handling.
        
    Example:
        >>> class MyInteractor:
        >>>     @classmethod
        >>>     @handle_http_exception
        >>>     async def call(cls, data, session):
        >>>         # Method logic that may raise exceptions
        >>>         pass
    """
    def wrapper(cls, *args, **kwargs):
        try:
            res = func(cls, *args, **kwargs)

        except HTTPException as http_ex:
            raise http_ex

        except Exception as e:
            traceback.print_exc()

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Data invalid",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return res

    return wrapper
