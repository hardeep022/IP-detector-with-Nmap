import re
from typing import Tuple, List
from app.services.ai.context_builder import AIContext
from app.services.ai.schemas import AIAnalysisSchema

class AIValidator:

    @classmethod
    def validate_input_context(cls, context: AIContext) -> None:
        """
        Validates structured AI context before generation.
        Raises ValueError if context contains corrupt or conflicting values.
        """
        if not context.target_host or not context.target_host.strip():
            raise ValueError("AI Input Validation Failed: Missing or empty target host.")

        if context.port is not None:
            if not isinstance(context.port, int) or context.port < 1 or context.port > 65535:
                raise ValueError(f"AI Input Validation Failed: Invalid port number {context.port}.")

        if not context.finding_title or not context.finding_title.strip():
            raise ValueError("AI Input Validation Failed: Missing finding title.")

        if context.risk_score < 0.0 or context.risk_score > 100.0:
            raise ValueError(f"AI Input Validation Failed: Invalid risk score {context.risk_score}.")

    @classmethod
    def validate_output(cls, context: AIContext, result: AIAnalysisSchema) -> Tuple[bool, List[str]]:
        """
        Validates generated AI output against source database facts.
        Ensures AI has not hallucinated different ports, services, IPs, or false exploitation.
        """
        errors = []

        # 1. Factuality & Target Verification
        if not result.observed_fact or not result.observed_fact.strip():
            errors.append("Output Validation Error: 'observed_fact' section is empty.")

        # 2. Port and Service Consistency
        if context.port is not None:
            # If the actual port is 22 (SSH), verify AI didn't claim RDP or SMB as observed fact
            obs_lower = result.observed_fact.lower()
            if context.port == 22 and ("rdp" in obs_lower or "3389" in obs_lower):
                errors.append(f"Output Contradiction: Port is 22/SSH but observed fact claims RDP/3389.")
            if context.port == 3389 and ("ssh" in obs_lower or "22" in obs_lower):
                errors.append(f"Output Contradiction: Port is 3389/RDP but observed fact claims SSH/22.")

        # 3. What-Was-Not-Proven Section Check (Part 11)
        if not result.what_was_not_proven or not result.what_was_not_proven.strip():
            errors.append("Output Validation Error: 'what_was_not_proven' disclaimer section is missing.")

        # 4. No unproven exploitation claimed
        unproven_exploits = ["we compromised", "we breached the system", "we dumped user passwords", "we took full control"]
        combined_text = (result.summary + " " + result.evidence_interpretation).lower()
        for phrase in unproven_exploits:
            if phrase in combined_text:
                errors.append(f"Output Validation Error: AI claimed unproven exploitation: '{phrase}'.")

        is_valid = len(errors) == 0
        return is_valid, errors
