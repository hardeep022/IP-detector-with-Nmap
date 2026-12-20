# RedOps AI — Risk Prioritization Model

The RedOps AI Risk Engine (`backend/app/services/risk_engine.py`) provides an explainable, deterministic mathematical formula to prioritize vulnerabilities across laboratory environments.

> [!IMPORTANT]
> **DISCLAIMER**
> "This score is an internal RedOps AI prioritization score and is not an official CVSS score."

---

## 🧮 Mathematical Formula

The final risk score ($R$) on a scale of $1$ to $100$ is computed as:

$$\text{Base Score} = (0.40 \times \text{Sev}) + (0.25 \times \text{CVSS Comp}) + (0.20 \times \text{Svc Imp}) + (0.15 \times \text{Conf})$$

$$\text{Final Risk Score} = \min\left(100, \max\left(1, \text{Base Score} \times \text{Exposure Factor}\right)\right)$$

---

## 📊 Weight Definitions

### 1. Severity Weights ($\text{Sev}$)
| Severity Level | Base Weight | Description |
| :--- | :--- | :--- |
| **Critical** | 100.0 | Severe potential impact requiring immediate remediation. |
| **High** | 75.0 | Significant security exposure requiring prompt attention. |
| **Medium** | 50.0 | Meaningful weakness that should be addressed. |
| **Low** | 25.0 | Limited exposure or lower-impact weakness. |
| **Informational** | 10.0 | Reconnaissance observation assisting security review. |

### 2. Exposure Factor ($\text{Exposure}$)
| Exposure Level | Multiplier | Scope Description |
| :--- | :--- | :--- |
| **High** | 1.00 | Direct external / laboratory access |
| **Medium** | 0.75 | Internal lab segment with wide access |
| **Low** | 0.50 | Isolated subnet or localhost binding |

### 3. Confidence Weights ($\text{Conf}$)
| Confidence Level | Base Score | Source Provenance |
| :--- | :--- | :--- |
| **High** | 100.0 | Directly observed scanner fact |
| **Medium** | 80.0 | Rule-based inference from combined facts |
| **Low** | 60.0 | Potential vulnerability requiring manual verification |

### 4. Service Importance ($\text{Svc Imp}$)
- **Database Services** (`mysql`, `postgresql`, `mongodb`): 95.0 pts
- **Remote Access Services** (`smb`, `rdp`, `ssh`): 85.0 - 90.0 pts
- **Web Services** (`http`, `https`): 80.0 - 85.0 pts
- **General Services**: 60.0 pts
