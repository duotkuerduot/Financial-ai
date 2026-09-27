# Personal Finance AI Backend

A Personal Finance AI FastAPI backend for a multi-agent financial reasoning assistant tailored to Kenyan financial reality. It accepts a user's financial story, extracts structured data, analyzes financial health, builds a realistic three-phase plan, and turns that plan into practical coaching guidance.

## Architecture

The system runs four agents in sequence:

1. Extractor Agent
   Converts messy financial text into structured `FinancialData`.
2. Analyst Agent
   Uses deterministic Python logic to compute savings rate, debt ratio, overspending risk, and financial health.
3. Planner Agent
   Uses Groq-powered LLM reasoning plus simulator outputs to build a three-phase plan:
   - Stabilization
   - Optimization
   - Wealth Building
4. Coach Agent
   Converts the plan into clear, human-sounding advice.

## Tech Stack

- Python 3.11+
- FastAPI
- Pydantic v2
- LangChain
- Groq via `langchain-groq`

## Project Structure

```text
financial-ai/
├── app/
│   ├── main.py
│   ├── api/
│   │   └── routes.py
│   ├── agents/
│   │   ├── extractor.py
│   │   ├── analyst.py
│   │   ├── planner.py
│   │   └── coach.py
│   ├── orchestrator/
│   │   └── workflow.py
│   ├── schemas/
│   │   └── financial.py
│   ├── services/
│   │   └── simulator.py
│   ├── core/
│   │   └── config.py
│   └── utils/
│       └── prompts.py
├── requirements.txt
└── README.md
```

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the `financial-ai` directory:

```env
GROQ_API_KEY=your_groq_api_key_here
EXTRACTOR_MODEL=llama-3.3-70b-versatile
PLANNER_MODEL=llama-3.3-70b-versatile
COACH_MODEL=llama-3.3-70b-versatile
TEMPERATURE=0.1
LOW_SAVINGS_THRESHOLD=0.10
HIGH_DEBT_THRESHOLD=0.20
DEFAULT_INVESTMENT_RETURN=0.10
DEFAULT_SAVINGS_INTEREST=0.05
DEFAULT_DEBT_INTEREST=0.18
```

The application will still start without the API key, but `/analyze` will return a configuration error until `GROQ_API_KEY` is set.

## Run The Server

From the `financial-ai` directory:

```bash
uvicorn app.main:app --reload
```

The API will start on `http://127.0.0.1:8000`.

## Endpoints

### `POST /analyze`

Request body:

```json
{
  "text": "I earn 120000 per month in Nairobi, spend about 70000 on rent, food, fare and bills, pay 18000 on loans, have 50000 in savings and want to clear debt then start investing."
}
```

Example response:

```json
{
  "data": {
    "currency": "KES",
    "monthly_income": 120000.0,
    "monthly_expenses": 70000.0,
    "monthly_debt_payments": 18000.0,
    "total_debt": 0.0,
    "emergency_savings": 50000.0,
    "investments": 0.0,
    "housing_cost": 0.0,
    "transport_cost": 0.0,
    "food_cost": 0.0,
    "utilities_cost": 0.0,
    "school_fees": 0.0,
    "dependents": 0,
    "employment_type": "unspecified",
    "income_stability": "unknown",
    "financial_goals": [
      "clear debt",
      "start investing"
    ],
    "current_challenges": [],
    "free_text_summary": "Salaried Nairobi worker with debt payoff and investing goals."
  },
  "analysis": {
    "net_monthly_cashflow": 32000.0,
    "savings_amount": 32000.0,
    "savings_rate": 0.2667,
    "debt_ratio": 0.15,
    "emergency_fund_months": 0.71,
    "health_score": 70,
    "stability_level": "recovering",
    "flags": {
      "low_savings": false,
      "high_debt": false,
      "overspending": false,
      "unstable_income": false
    },
    "key_issues": [
      "Emergency fund covers less than one month of expenses."
    ],
    "strengths": [
      "There is still positive monthly cashflow to work with.",
      "You already have some emergency savings in place.",
      "Debt payments are still within a manageable range.",
      "The user has explicit financial goals, which makes planning easier."
    ]
  },
  "plan": {
    "headline": "Build stability first, then grow steadily.",
    "rationale": "The user has positive cashflow but still needs a stronger emergency base before moving into wealth-building.",
    "budget_targets": {
      "essentials": 70000.0,
      "debt_payments": 18000.0,
      "emergency_savings": 12000.0,
      "investing": 0.0,
      "lifestyle_flex": 20000.0
    },
    "phase_1": {
      "phase_name": "Stabilization",
      "duration_months": 3,
      "priority": "Protect cashflow",
      "goals": [
        "Stop financial leakage",
        "Build the first emergency buffer"
      ],
      "actions": [
        "Automate emergency savings after salary hits",
        "Trim avoidable spending categories tied to the user's story"
      ],
      "success_metrics": [
        "Positive cashflow each month",
        "Emergency savings rising consistently"
      ],
      "warnings": []
    },
    "phase_2": {
      "phase_name": "Optimization",
      "duration_months": 6,
      "priority": "Accelerate debt cleanup",
      "goals": [
        "Reduce debt pressure",
        "Create a cleaner monthly budget"
      ],
      "actions": [
        "Channel extra surplus into the most expensive debt first"
      ],
      "success_metrics": [
        "Lower debt servicing ratio"
      ],
      "warnings": []
    },
    "phase_3": {
      "phase_name": "Wealth Building",
      "duration_months": 12,
      "priority": "Start long-term investing",
      "goals": [
        "Begin disciplined investing after stability is proven"
      ],
      "actions": [
        "Consider low-risk options such as MMFs, SACCO savings, or T-bills once emergency targets are met"
      ],
      "success_metrics": [
        "Consistent monthly investing"
      ],
      "warnings": []
    },
    "guardrails": [
      "Do not start investing before the emergency fund is on track."
    ],
    "planning_assumptions": [
      "Income remains broadly stable."
    ],
    "recommended_products": [
      "High-liquidity savings account",
      "Money market fund",
      "Treasury bills"
    ]
  },
  "response": "Your first job is to tighten the cashflow and strengthen your emergency buffer before you move into investing..."
}
```

## Notes

- The Extractor, Planner, and Coach agents use Groq-backed LLM calls.
- The Analyst agent is pure Python.
- The Planner uses simulator outputs for projections, monthly targets, and scenario comparisons.
- All amounts are handled in Kenyan shillings (KES).
