# Stage 5 Documentation — AI Security Analyst

RedOps AI has been upgraded to a Stage 5 architecture incorporating a defensive-minded AI Security Analyst provider abstraction layer, prompt injection defenses, Pydantic structured output validation, regeneration history, and interactive analyst Q&A.

---

## 🛠️ 1. AI Security Analyst Architecture

The AI module acts strictly as an **analyst assistant** for human penetration testers.

```
[Finding Detail View / AI Analyst Workspace]
                     |
                     v
   [POST /api/findings/{id}/ai-analysis]
                     |
                     v
[Sanitize Context & Input (Strip secrets/tokens)]
                     |
                     v
 [Wrap Evidence in <UNTRUSTED_SCANNER_EVIDENCE>]
                     |
                     v
[AIProvider Factory (MockProvider / OpenAIProvider)]
                     |
                     v
  [Validate Output with Pydantic AIAnalysisSchema]
                     |
                     v
 [Persist AIAnalysis Record (is_latest = True)]
                     |
                     v
[Render 3-Panel UI with Fact vs Inference Breakdown]
```

---

## 🛡️ 2. Key Defensive Safeguards

1. **Prompt Injection Defense**: Scanner evidence and user notes are treated as untrusted data and wrapped in `<UNTRUSTED_SCANNER_EVIDENCE>` delimiters. System instructions prohibit evaluating user inputs as commands.
2. **Human Control Guarantee**: AI severity suggestions do not overwrite rule engine severity automatically. The UI provides explicit `[Keep Rule Severity]` and `[Accept AI Suggestion]` buttons.
3. **Fact vs Inference Separation**: The UI displays distinct visual cards for `OBSERVED FACT`, `INFERENCE`, `POTENTIAL IMPACT`, and `RECOMMENDATION`.
4. **Backend Rate-Limiting Cooldown**: 3-second cooldown per resource prevents request spamming.
5. **Offline Mock Fallback**: Runs in 100% offline mode (`AI_PROVIDER=mock`) with badge `"AI-GENERATED ANALYSIS — DEMO"`.

---

## 📡 3. REST API Specification

| Domain | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| **Analysis** | POST | `/api/findings/{finding_id}/ai-analysis` | Generate & persist AI analysis |
| | GET | `/api/findings/{finding_id}/ai-analysis` | Get complete analysis history for finding |
| | POST | `/api/findings/{finding_id}/ai-analysis/regenerate` | Generate new version while preserving history |
| **Project Summary**| POST | `/api/projects/{project_id}/ai-summary` | Generate project-level executive AI summary |
| **Analyst Q&A** | POST | `/api/projects/{project_id}/ai-question` | Interactive Q&A over project findings |
| | GET | `/api/projects/{project_id}/ai-analyses` | List all project AI analyses |

---

## 🧪 4. Testing & Verification

Automated test suite `tests/test_stage5_ai_analyst.py`:

```powershell
$env:PYTHONPATH="backend"
python -m pytest tests/
```

### Verified Test Cases
- Structured output validation (`test_mock_provider_structured_output`)
- Input sanitization & prompt injection delimiters (`test_input_sanitization_and_prompt_injection_delimiters`)
- Rate limiting cooldown (`test_rate_limiting_cooldown`)
- Analysis history preservation (`test_finding_analysis_history_preservation`)
- Project summary & Q&A (`test_project_summary_and_questions`)
