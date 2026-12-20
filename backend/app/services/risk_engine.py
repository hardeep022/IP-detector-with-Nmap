from typing import Any, Dict

class RiskEngine:
    SEVERITY_WEIGHTS = {
        "CRITICAL": 100.0,
        "HIGH": 75.0,
        "MEDIUM": 50.0,
        "LOW": 25.0,
        "INFORMATIONAL": 10.0,
        "INFO": 10.0
    }

    EXPOSURE_WEIGHTS = {
        "HIGH": 1.0,      # Direct internet/external laboratory access
        "MEDIUM": 0.75,   # Internal lab segment
        "LOW": 0.5        # Localhost / isolated subnet
    }

    CONFIDENCE_WEIGHTS = {
        "HIGH": 100.0,
        "MEDIUM": 80.0,
        "LOW": 60.0
    }

    SERVICE_IMPORTANCE_MAP = {
        "ssh": 85.0,
        "http": 80.0,
        "https": 85.0,
        "mysql": 95.0,
        "postgresql": 95.0,
        "mongodb": 95.0,
        "smb": 90.0,
        "microsoft-ds": 90.0,
        "ftp": 70.0,
        "rdp": 90.0,
        "ms-wbt-server": 90.0,
        "telnet": 80.0
    }

    @classmethod
    def calculate_risk_score(
        cls,
        severity: str,
        cvss_score: float = 7.0,
        exposure_level: str = "High",
        service_name: str = "",
        confidence_score: Any = "High"
    ) -> Dict[str, Any]:
        sev_upper = str(severity).upper()
        sev_weight = cls.SEVERITY_WEIGHTS.get(sev_upper, 30.0)
        
        cvss_comp = min(max(float(cvss_score), 0.0), 10.0) * 10.0
        
        exp_upper = str(exposure_level).upper()
        exp_weight = cls.EXPOSURE_WEIGHTS.get(exp_upper, 0.75)
        
        if isinstance(confidence_score, (int, float)):
            conf_comp = min(max(float(confidence_score), 0.0), 100.0)
        else:
            conf_upper = str(confidence_score).upper()
            conf_comp = cls.CONFIDENCE_WEIGHTS.get(conf_upper, 80.0)

        svc_importance = 60.0
        if service_name:
            for s_key, score in cls.SERVICE_IMPORTANCE_MAP.items():
                if s_key in str(service_name).lower():
                    svc_importance = score
                    break

        # Weighted Prioritization Formula:
        # Base = (40% Sev) + (25% CVSS Comp) + (20% Svc Importance) + (15% Confidence)
        base = (sev_weight * 0.40) + (cvss_comp * 0.25) + (svc_importance * 0.20) + (conf_comp * 0.15)
        final_score = round(base * exp_weight, 1)
        final_score = min(max(final_score, 1.0), 100.0)

        if final_score >= 85.0:
            risk_level = "Critical"
        elif final_score >= 70.0:
            risk_level = "High"
        elif final_score >= 45.0:
            risk_level = "Medium"
        elif final_score >= 20.0:
            risk_level = "Low"
        else:
            risk_level = "Informational"

        explanation = (
            f"Internal Prioritization Risk Score: {final_score}/100 ({risk_level})\n"
            f"• Severity ({sev_upper}): {sev_weight} pts [40% weight]\n"
            f"• CVSS Reference ({cvss_score}): {cvss_comp} pts [25% weight]\n"
            f"• Service Importance ({service_name or 'General'}): {svc_importance} pts [20% weight]\n"
            f"• Confidence: {conf_comp} pts [15% weight]\n"
            f"• Exposure Factor ({exp_upper}): x{exp_weight}\n"
            f"Disclaimer: This score is an internal RedOps AI prioritization score and is not an official CVSS score."
        )

        return {
            "severity_weight": sev_weight,
            "cvss_component": cvss_comp,
            "exposure_weight": exp_weight,
            "service_importance": svc_importance,
            "confidence_score": conf_comp,
            "final_risk_score": final_score,
            "risk_level": risk_level,
            "formula_explanation": explanation,
            "score_breakdown": {
                "severity_pct": round((sev_weight * 0.40), 1),
                "cvss_pct": round((cvss_comp * 0.25), 1),
                "service_pct": round((svc_importance * 0.20), 1),
                "confidence_pct": round((conf_comp * 0.15), 1)
            }
        }
