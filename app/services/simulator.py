from __future__ import annotations

from app.core.config import Settings
from app.schemas.financial import (
    FinancialAnalysis,
    FinancialData,
    ProjectionResult,
    ScenarioComparison,
    SimulationSummary,
)


def compound_savings_projection(
    starting_balance: float,
    monthly_contribution: float,
    annual_rate: float,
    years: int,
) -> ProjectionResult:
    monthly_rate = annual_rate / 12
    months = years * 12

    if months <= 0:
        raise ValueError("Projection years must be at least 1.")

    if monthly_rate == 0:
        future_value = starting_balance + (monthly_contribution * months)
    else:
        future_value = (starting_balance * ((1 + monthly_rate) ** months)) + (
            monthly_contribution * ((((1 + monthly_rate) ** months) - 1) / monthly_rate)
        )

    total_contributions = starting_balance + (monthly_contribution * months)
    interest_earned = max(future_value - total_contributions, 0.0)

    return ProjectionResult(
        years=years,
        starting_balance=round(starting_balance, 2),
        monthly_contribution=round(monthly_contribution, 2),
        annual_rate=round(annual_rate, 4),
        future_value=round(future_value, 2),
        total_contributions=round(total_contributions, 2),
        interest_earned=round(interest_earned, 2),
    )


def required_monthly_savings(
    target_amount: float,
    current_savings: float,
    annual_rate: float,
    years: int,
) -> float:
    if years <= 0:
        raise ValueError("Savings horizon must be at least 1 year.")

    months = years * 12
    monthly_rate = annual_rate / 12

    if target_amount <= current_savings:
        return 0.0

    if monthly_rate == 0:
        return round((target_amount - current_savings) / months, 2)

    future_value_of_current = current_savings * ((1 + monthly_rate) ** months)
    numerator = max(target_amount - future_value_of_current, 0.0) * monthly_rate
    denominator = ((1 + monthly_rate) ** months) - 1

    if denominator <= 0:
        return 0.0

    return round(numerator / denominator, 2)


def financial_health_score(data: FinancialData, analysis: FinancialAnalysis, settings: Settings) -> int:
    score = 50

    if analysis.savings_rate >= 0.20:
        score += 20
    elif analysis.savings_rate >= settings.low_savings_threshold:
        score += 10
    else:
        score -= 15

    if analysis.debt_ratio <= 0.10:
        score += 15
    elif analysis.debt_ratio <= settings.high_debt_threshold:
        score += 5
    else:
        score -= 20

    if analysis.emergency_fund_months >= settings.emergency_fund_target_months:
        score += 15
    elif analysis.emergency_fund_months >= 1:
        score += 5
    else:
        score -= 10

    if analysis.flags.overspending:
        score -= 15

    if data.income_stability == "stable":
        score += 10
    elif data.income_stability == "unstable":
        score -= 10

    return max(0, min(100, int(round(score))))


def scenario_comparison(
    data: FinancialData,
    analysis: FinancialAnalysis,
    settings: Settings,
) -> SimulationSummary:
    target_emergency_fund = round(data.monthly_expenses * settings.emergency_fund_target_months, 2)

    current_monthly_savings = max(analysis.savings_amount, 0.0)

    baseline_required = required_monthly_savings(
        target_amount=max(target_emergency_fund, data.emergency_savings + (data.monthly_income * 0.50)),
        current_savings=data.emergency_savings,
        annual_rate=settings.default_savings_interest,
        years=2,
    )

    if analysis.flags.overspending:
        improved_monthly_savings = max(0.0, min(data.monthly_income * 0.05, current_monthly_savings))
    elif analysis.flags.high_debt:
        improved_monthly_savings = max(data.monthly_income * 0.08, min(baseline_required, data.monthly_income * 0.15))
    else:
        improved_monthly_savings = max(data.monthly_income * 0.15, baseline_required)

    current_projection = compound_savings_projection(
        starting_balance=data.emergency_savings,
        monthly_contribution=current_monthly_savings,
        annual_rate=settings.default_savings_interest,
        years=5,
    )
    improved_projection = compound_savings_projection(
        starting_balance=data.emergency_savings,
        monthly_contribution=round(max(improved_monthly_savings, 0.0), 2),
        annual_rate=settings.default_investment_return,
        years=5,
    )

    score = financial_health_score(data, analysis, settings)

    comparison = ScenarioComparison(
        current_projection=current_projection,
        improved_projection=improved_projection,
        delta_future_value=round(
            improved_projection.future_value - current_projection.future_value,
            2,
        ),
        delta_monthly_contribution=round(
            improved_projection.monthly_contribution - current_projection.monthly_contribution,
            2,
        ),
    )

    return SimulationSummary(
        target_emergency_fund=target_emergency_fund,
        required_monthly_savings=round(max(baseline_required, 0.0), 2),
        health_score=score,
        current_projection=current_projection,
        improved_projection=improved_projection,
        scenario_comparison=comparison,
    )
