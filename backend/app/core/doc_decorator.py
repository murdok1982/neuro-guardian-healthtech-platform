from functools import wraps
from typing import Any, Callable, Dict, List, Optional, Type

from fastapi import HTTPException
from pydantic import BaseModel


def document_endpoint(
    summary: str = "",
    description: str = "",
    tags: Optional[List[str]] = None,
    responses: Optional[Dict[int, Dict[str, Any]]] = None,
    errors: Optional[List[Type[HTTPException]]] = None,
    examples: Optional[Dict[str, Any]] = None,
) -> Callable:
    """Decorador para documentar endpoints con OpenAPI detallado."""

    def decorator(func: Callable) -> Callable:
        func._neuro_doc = {
            "summary": summary,
            "description": description,
            "tags": tags or [],
            "responses": responses or {},
            "errors": errors or [],
            "examples": examples or {},
        }
        return func

    return decorator
