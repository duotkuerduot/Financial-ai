from __future__ import annotations

from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from app.core.config import Settings
from app.schemas.financial import (
    FinancialAnalysis,
    FinancialData,
    FinancialPlan,
    SimulationSummary,
)
from app.utils.prompts import COACH_PROMPT


class CoachAgent:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.prompt = ChatPromptTemplate.from_template(COACH_PROMPT)
        self.llm = self._build_llm()

    def _build_llm(self) -> ChatGroq:
        if not self.settings.groq_api_key:
            raise RuntimeError("GROQ_API_KEY is missing. Set it in your environment or .env file.")

        return ChatGroq(
            model=self.settings.coach_model,
            temperature=self.settings.temperature,
            groq_api_key=self.settings.groq_api_key,
        )

    def _fallback_response(
        self,
        analysis: FinancialAnalysis,
        simulation: SimulationSummary,
        plan: FinancialPlan,
    ) -> str:
        first_action = plan.phase_1.actions[0] if plan.phase_1.actions else "tighten the monthly budget"
        status_line = (
            f"Your finances are currently {analysis.stability_level}, with a health score of "
            f"{analysis.health_score}/100."
        )
        cashflow_line = (
            f"You are left with about KES {analysis.net_monthly_cashflow:,.0f} each month after "
            f"expenses and debt payments."
        )
        next_step_line = f"Start with this first: {first_action}."
        projection_line = (
            f"If you move toward the improved plan, your 5-year savings projection improves by about "
            f"KES {simulation.scenario_comparison.delta_future_value:,.0f}."
        )
        return " ".join([status_line, cashflow_line, next_step_line, projection_line])

    async def run(
        self,
        data: FinancialData,
        analysis: FinancialAnalysis,
        simulation: SimulationSummary,
        plan: FinancialPlan,
    ) -> str:
        try:
            chain = self.prompt | self.llm
            result = await chain.ainvoke(
                {
                    "data": data.model_dump_json(indent=2),
                    "analysis": analysis.model_dump_json(indent=2),
                    "simulation": simulation.model_dump_json(indent=2),
                    "plan": plan.model_dump_json(indent=2),
                }
            )
            return result.content.strip()
        except Exception:
            return self._fallback_response(analysis, simulation, plan)
