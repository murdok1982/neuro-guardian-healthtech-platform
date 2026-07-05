import uuid
from typing import Any, Dict, Optional, Union

from fastapi import HTTPException, status
from fastapi.responses import JSONResponse


class ProblemDetail(HTTPException):

    def __init__(
        self,
        type: str = "about:blank",
        title: str = "Error",
        status_code: int = status.HTTP_400_BAD_REQUEST,
        detail: str = "",
        instance: Optional[str] = None,
        trace_id: Optional[str] = None,
        extra: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(status_code=status_code, detail=detail)
        self.type = type
        self.title = title
        self.instance = instance
        self.trace_id = trace_id or str(uuid.uuid4())
        self.extra = extra or {}

    def to_dict(self) -> Dict[str, Any]:
        payload: Dict[str, Any] = {
            "type": self.type,
            "title": self.title,
            "status": self.status_code,
            "detail": self.detail or self.title,
            "trace_id": self.trace_id,
        }
        if self.instance:
            payload["instance"] = self.instance
        payload.update(self.extra)
        return payload


def problem_detail_response(problem: ProblemDetail) -> JSONResponse:
    return JSONResponse(
        status_code=problem.status_code,
        content=problem.to_dict(),
        headers={"X-Trace-ID": problem.trace_id},
    )


def as_problem_detail(exc: Union[HTTPException, Exception]) -> ProblemDetail:
    if isinstance(exc, ProblemDetail):
        return exc
    if isinstance(exc, HTTPException):
        return ProblemDetail(
            type="about:blank",
            title="HTTP Error",
            status_code=exc.status_code,
            detail=exc.detail if isinstance(exc.detail, str) else str(exc.detail),
        )
    return ProblemDetail(
        type="about:blank",
        title="Internal Server Error",
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Ocurrió un error interno",
    )
