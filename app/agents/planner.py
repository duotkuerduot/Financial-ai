from __future__ import annotations

import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from app.core.config import Settings
from app.schemas.financial import (
    FinancialAnalysis,
    FinancialData,
    FinancialPlan,
    PlanBudgetTargets,
    SimulationSummary,
)
from app.utils.prompts import PLANNER_PROMPT


class PlannerAgent:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.prompt = ChatPromptTemplate.from_template(PLANNER_PROMPT)
        self.llm = self._build_llm()

    def _build_llm(self) -> ChatGroq:
        if not self.settings.groq_api_key:
            raise RuntimeError("GROQ_API_KEY is missing. Set it in your environment or .env file.")

        return ChatGroq(
            model=self.settings.planner_model,
            temperature=self.settings.temperature,
            groq_api_key=self.settings.groq_api_key,
        )

    def _budget_targets(
        self,
        data: FinancialData,
        analysis: FinancialAnalysis,
        simulation: SimulationSummary,
    ) -> PlanBudgetTargets:
        income = data.monthly_income
        debt_target = round(
            min(
                max(
                    data.monthly_debt_payments,
                    income
                    * (0.25 if analysis.flags.high_debt else 0.10 if data.total_debt > 0 else 0.0),
                ),
                income,
            ),
            2,
        )
        essentials = round(min(data.monthly_expenses, max(income - debt_target, 0.0)), 2)
        remaining_after_core = max(income - essentials - debt_target, 0.0)

        if analysis.stability_level == "unstable":
            investing = 0.0
            emergency = round(min(remaining_after_core, income * 0.05), 2)
        elif analysis.flags.high_debt:
            investing = 0.0
            emergency = round(
                min(
                    remaining_after_core,
                    max(simulation.required_monthly_savings, income * 0.08),
                ),
                2,
            )
        else:
            emergency = round(
                min(
                    remaining_after_core,
                    max(simulation.required_monthly_savings * 0.70, income * 0.10),
                ),
                2,
            )
            investing = round(
                min(
                    max(remaining_after_core - emergency, 0.0),
                    income * 0.10,
                ),
                2,
            )

        lifestyle_flex = round(max(income - essentials - debt_target - emergency - investing, 0.0), 2)

        if essentials + debt_target + emergency + investing > income:
            overflow = (essentials + debt_target + emergency + investing) - income
            emergency = round(max(emergency - overflow, 0.0), 2)
            lifestyle_flex = 0.0

        return PlanBudgetTargets(
            essentials=essentials,
            debt_payments=round(debt_target, 2),
            emergency_savings=round(emergency, 2),
            investing=round(investing, 2),
            lifestyle_flex=round(lifestyle_flex, 2),
        )

    def _enforce_guardrails(
        self,
        plan: FinancialPlan,
        data: FinancialData,
        analysis: FinancialAnalysis,
        simulation: SimulationSummary,
    ) -> FinancialPlan:
        budget_targets = self._budget_targets(data, analysis, simulation)

        guardrails = list(plan.guardrails)

        if analysis.stability_level == "unstable" and not any(
            "no investing" in item.lower() for item in guardrails
        ):
            guardrails.append("No investing until cashflow is positive and the emergency buffer is growing.")

        if analysis.flags.high_debt and not any(
            "debt" in item.lower() and "priority" in item.lower() for item in guardrails
        ):
            guardrails.append("Debt reduction stays the priority before aggressive investing.")

        if analysis.flags.overspending and not any(
            "budget" in item.lower() for item in guardrails
        ):
            guardrails.append("Budget cuts must happen before any growth plan can work.")

        phase_1 = plan.phase_1.model_copy(update={"phase_name": "Stabilization"})
        phase_2 = plan.phase_2.model_copy(update={"phase_name": "Optimization"})
        phase_3 = plan.phase_3.model_copy(update={"phase_name": "Wealth Building"})

        if analysis.stability_level == "unstable" and budget_targets.investing > 0:
            budget_targets = budget_targets.model_copy(update={"investing": 0.0})

        return plan.model_copy(
            update={
                "budget_targets": budget_targets,
                "guardrails": guardrails,
                "phase_1": phase_1,
                "phase_2": phase_2,
                "phase_3": phase_3,
            }
        )

    async def run(
        self,
        data: FinancialData,
        analysis: FinancialAnalysis,
        simulation: SimulationSummary,
    ) -> FinancialPlan:
        chain = self.prompt | self.llm.with_structured_output(FinancialPlan)
        plan = await chain.ainvoke(
            {
                "schema": json.dumps(FinancialPlan.model_json_schema(), ensure_ascii=True),
                "data": data.model_dump_json(indent=2),
                "analysis": analysis.model_dump_json(indent=2),
                "simulation": simulation.model_dump_json(indent=2),
            }
        )
        return self._enforce_guardrails(plan, data, analysis, simulation)
