from __future__ import annotations

import logging

from app.agents.analyst import AnalystAgent
from app.agents.coach import CoachAgent
from app.agents.extractor import ExtractorAgent
from app.agents.planner import PlannerAgent
from app.core.config import Settings, get_settings
from app.schemas.financial import AnalyzeResponse
from app.services.simulator import scenario_comparison

logger = logging.getLogger(__name__)


class WorkflowConfigurationError(RuntimeError):
    pass


class WorkflowExecutionError(RuntimeError):
    pass


class FinancialWorkflow:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    async def run(self, text: str) -> AnalyzeResponse:
        try:
            extractor = ExtractorAgent(self.settings)
            analyst = AnalystAgent(self.settings)
            planner = PlannerAgent(self.settings)
            coach = CoachAgent(self.settings)
        except RuntimeError as exc:
            raise WorkflowConfigurationError(str(exc)) from exc

        try:
            data = await extractor.run(text)
            analysis = analyst.run(data)
            simulation = scenario_comparison(data, analysis, self.settings)
            analysis = analysis.model_copy(update={"health_score": simulation.health_score})
            plan = await planner.run(data, analysis, simulation)
            response = await coach.run(data, analysis, simulation, plan)

            return AnalyzeResponse(
                data=data,
                analysis=analysis,
                plan=plan,
                response=response,
            )
        except WorkflowConfigurationError:
            raise
        except Exception as exc:
            logger.exception("Financial workflow execution failed.")
            raise WorkflowExecutionError("Unable to complete the financial analysis request.") from exc
