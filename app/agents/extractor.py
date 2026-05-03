from __future__ import annotations

import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from app.core.config import Settings
from app.schemas.financial import FinancialData
from app.utils.prompts import EXTRACTOR_PROMPT


class ExtractorAgent:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.prompt = ChatPromptTemplate.from_template(EXTRACTOR_PROMPT)
        self.llm = self._build_llm()

    def _build_llm(self) -> ChatGroq:
        if not self.settings.groq_api_key:
            raise RuntimeError("GROQ_API_KEY is missing. Set it in your environment or .env file.")

        return ChatGroq(
            model=self.settings.extractor_model,
            temperature=0.0,
            groq_api_key=self.settings.groq_api_key,
        )

    async def run(self, text: str) -> FinancialData:
        chain = self.prompt | self.llm.with_structured_output(FinancialData)
        result = await chain.ainvoke(
            {
                "schema": json.dumps(FinancialData.model_json_schema(), ensure_ascii=True),
                "text": text,
            }
        )
        return result
