"""
Standardized API response wrapper.
"""

from typing import Any, Optional

from pydantic import BaseModel


class APIResponse(BaseModel):
    """
    Every endpoint returns data in this envelope so clients always see
    a consistent shape:

        {
            "success": true,
            "message": "...",
            "data": { ... }
        }
    """
    success: bool = True
    message: str = ""
    data: Optional[Any] = None
