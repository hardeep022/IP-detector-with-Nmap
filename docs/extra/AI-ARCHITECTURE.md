# RedOps AI — AI Architecture Specification

The AI Security Analyst is built around a vendor-agnostic provider pattern (`backend/app/services/ai/provider.py`).

---

## 🏛️ Provider Abstraction Hierarchy

```
                 +-------------------+
                 |    AIProvider     | (Abstract Base Class)
                 +---------+---------+
                           |
            +--------------+--------------+
            |                             |
            v                             v
  +------------------+          +------------------+
  |  MockAIProvider  |          |  OpenAIProvider  |
  |  (Offline Demo)  |          | (Live LLM API)   |
  +------------------+          +------------------+
```

---

## 📋 Pydantic Structured Output Validation

All provider implementations return validated Pydantic model objects:

- `AIAnalysisSchema`: `summary`, `why_it_matters`, `potential_impact`, `evidence_interpretation`, `recommended_action`, `next_investigation_step`, `severity_assessment`, `severity_reason`, `confidence_assessment`, `limitations`.
- `ProjectSummarySchema`: `executive_summary`, `overall_risk_assessment`, `top_findings`, `most_important_observations`, `recommended_priorities`, `limitations`.
- `AIQuestionResponse`: `answer`, `supporting_findings`, `limitations`.
