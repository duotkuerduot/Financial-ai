from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.orchestrator.workflow import (
    FinancialWorkflow,
    WorkflowConfigurationError,
    WorkflowExecutionError,
)
from app.schemas.financial import AnalyzeRequest, AnalyzeResponse

router = APIRouter(tags=["analysis"])


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_finances(payload: AnalyzeRequest) -> AnalyzeResponse:
    workflow = FinancialWorkflow()

    try:
        return await workflow.run(payload.text)
    except WorkflowConfigurationError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except WorkflowExecutionError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
