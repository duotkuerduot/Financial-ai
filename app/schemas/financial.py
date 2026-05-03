from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=10, description="User's financial story in plain language.")

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 10:
            raise ValueError("Financial story must contain enough detail to analyze.")
        return cleaned


class FinancialData(BaseModel):
    currency: Literal["KES"] = "KES"
    monthly_income: float = Field(default=0.0, ge=0)
    monthly_expenses: float = Field(
        default=0.0,
        ge=0,
        description="Monthly living expenses excluding debt payments.",
    )
    monthly_debt_payments: float = Field(default=0.0, ge=0)
    total_debt: float = Field(default=0.0, ge=0)
    emergency_savings: float = Field(default=0.0, ge=0)
    investments: float = Field(default=0.0, ge=0)
    housing_cost: float = Field(default=0.0, ge=0)
    transport_cost: float = Field(default=0.0, ge=0)
    food_cost: float = Field(default=0.0, ge=0)
    utilities_cost: float = Field(default=0.0, ge=0)
    school_fees: float = Field(default=0.0, ge=0)
    dependents: int = Field(default=0, ge=0)
    employment_type: str = Field(default="unspecified")
    income_stability: Literal["stable", "unstable", "unknown"] = "unknown"
    financial_goals: list[str] = Field(default_factory=list)
    current_challenges: list[str] = Field(default_factory=list)
    free_text_summary: str = Field(default="")


class FinancialFlags(BaseModel):
    low_savings: bool
    high_debt: bool
    overspending: bool
    unstable_income: bool


class FinancialAnalysis(BaseModel):
    net_monthly_cashflow: float
    savings_amount: float
    savings_rate: float
    debt_ratio: float
    emergency_fund_months: float
    health_score: int = Field(ge=0, le=100)
    stability_level: Literal["unstable", "recovering", "stable"]
    flags: FinancialFlags
    key_issues: list[str] = Field(default_factory=list)
    strengths: list[str] = Field(default_factory=list)


class ProjectionResult(BaseModel):
    years: int = Field(ge=1)
    starting_balance: float = Field(ge=0)
    monthly_contribution: float = Field(ge=0)
    annual_rate: float = Field(ge=0)
    future_value: float = Field(ge=0)
    total_contributions: float = Field(ge=0)
    interest_earned: float = Field(ge=0)


class ScenarioComparison(BaseModel):
    current_projection: ProjectionResult
    improved_projection: ProjectionResult
    delta_future_value: float
    delta_monthly_contribution: float


class SimulationSummary(BaseModel):
    target_emergency_fund: float = Field(ge=0)
    required_monthly_savings: float = Field(ge=0)
    health_score: int = Field(ge=0, le=100)
    current_projection: ProjectionResult
    improved_projection: ProjectionResult
    scenario_comparison: ScenarioComparison


class PlanBudgetTargets(BaseModel):
    essentials: float = Field(ge=0)
    debt_payments: float = Field(ge=0)
    emergency_savings: float = Field(ge=0)
    investing: float = Field(ge=0)
    lifestyle_flex: float = Field(ge=0)


class PhasePlan(BaseModel):
    phase_name: Literal["Stabilization", "Optimization", "Wealth Building"]
    duration_months: int = Field(ge=1)
    priority: str
    goals: list[str] = Field(default_factory=list)
    actions: list[str] = Field(default_factory=list)
    success_metrics: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class FinancialPlan(BaseModel):
    headline: str
    rationale: str
    budget_targets: PlanBudgetTargets
    phase_1: PhasePlan
    phase_2: PhasePlan
    phase_3: PhasePlan
    guardrails: list[str] = Field(default_factory=list)
    planning_assumptions: list[str] = Field(default_factory=list)
    recommended_products: list[str] = Field(default_factory=list)


class AnalyzeResponse(BaseModel):
    data: FinancialData
    analysis: FinancialAnalysis
    plan: FinancialPlan
    response: str
