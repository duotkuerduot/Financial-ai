from __future__ import annotations

from app.core.config import Settings
from app.schemas.financial import FinancialAnalysis, FinancialData, FinancialFlags
from app.services.simulator import financial_health_score


class AnalystAgent:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def run(self, data: FinancialData) -> FinancialAnalysis:
        income = data.monthly_income
        living_expenses = data.monthly_expenses
        debt_payments = data.monthly_debt_payments

        total_outflows = living_expenses + debt_payments
        savings_amount = income - total_outflows
        savings_rate = (savings_amount / income) if income > 0 else 0.0
        debt_ratio = (debt_payments / income) if income > 0 else 0.0
        emergency_fund_months = (
            data.emergency_savings / living_expenses if living_expenses > 0 else 0.0
        )

        flags = FinancialFlags(
            low_savings=savings_rate < self.settings.low_savings_threshold,
            high_debt=debt_ratio > self.settings.high_debt_threshold,
            overspending=total_outflows > income if income > 0 else True,
            unstable_income=data.income_stability == "unstable",
        )

        if flags.overspending or flags.high_debt or emergency_fund_months < 1:
            stability_level = "unstable"
        elif flags.low_savings or emergency_fund_months < self.settings.emergency_fund_target_months:
            stability_level = "recovering"
        else:
            stability_level = "stable"

        key_issues: list[str] = []
        strengths: list[str] = []

        if flags.overspending:
            key_issues.append("Monthly spending and debt payments are higher than income.")
        if flags.low_savings:
            key_issues.append("Savings rate is below the 10% minimum target.")
        if flags.high_debt:
            key_issues.append("Debt servicing is above the 20% caution threshold.")
        if flags.unstable_income:
            key_issues.append("Income is unstable, so cash-buffer discipline matters more.")
        if emergency_fund_months < 1:
            key_issues.append("Emergency fund covers less than one month of expenses.")

        if savings_amount > 0:
            strengths.append("There is still positive monthly cashflow to work with.")
        if data.emergency_savings > 0:
            strengths.append("You already have some emergency savings in place.")
        if debt_ratio <= self.settings.high_debt_threshold:
            strengths.append("Debt payments are still within a manageable range.")
        if data.financial_goals:
            strengths.append("The user has explicit financial goals, which makes planning easier.")

        provisional = FinancialAnalysis(
            net_monthly_cashflow=round(savings_amount, 2),
            savings_amount=round(savings_amount, 2),
            savings_rate=round(savings_rate, 4),
            debt_ratio=round(debt_ratio, 4),
            emergency_fund_months=round(emergency_fund_months, 2),
            health_score=0,
            stability_level=stability_level,
            flags=flags,
            key_issues=key_issues,
            strengths=strengths,
        )

        score = financial_health_score(data, provisional, self.settings)
        return provisional.model_copy(update={"health_score": score})
