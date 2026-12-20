from dataclasses import dataclass, field
from typing import List, Dict, Any, Callable, Optional

@dataclass
class Rule:
    rule_id: str
    name: str
    description: str
    category: str
    severity: str        # Critical, High, Medium, Low, Informational
    confidence: str      # High, Medium, Low
    recommendation: str
    condition_func: Callable[[Dict[str, Any]], bool]
    enabled: bool = True
    mitre_techniques: List[Dict[str, str]] = field(default_factory=list) # [{"technique_id": "T1046", "rationale": "..."}]

class RuleRegistry:
    _rules: Dict[str, Rule] = {}

    @classmethod
    def register_rule(cls, rule: Rule):
        cls._rules[rule.rule_id] = rule

    @classmethod
    def get_all_rules(cls) -> List[Rule]:
        return list(cls._rules.values())

    @classmethod
    def get_rule(cls, rule_id: str) -> Optional[Rule]:
        return cls._rules.get(rule_id)

    @classmethod
    def clear_rules(cls):
        cls._rules.clear()
