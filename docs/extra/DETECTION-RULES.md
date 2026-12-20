# RedOps AI — Detection Rules Catalog

Detection rules in RedOps AI are modular, deterministic rule definitions stored in `backend/app/rules/`.

---

## 🔍 Rule Structure

Every rule consists of a structured `Rule` dataclass:

```python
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
```

---

## 📋 Active Detection Rules Catalog

### 1. `REDOPS-ADMIN-001`: Exposed Remote Administration Interface
- **Category**: Remote Administration
- **Default Severity**: High
- **Default Confidence**: High
- **Condition**: Triggers when `ssh` (22), `rdp` (3389), or `telnet` (23) services are open.
- **Defensive Recommendation**: Restrict access using VPN controls, enforce MFA, and isolate management services.

### 2. `REDOPS-ADMIN-002`: Unencrypted Legacy Protocol Exposure
- **Category**: Remote Administration
- **Default Severity**: High
- **Default Confidence**: High
- **Condition**: Triggers when cleartext services (`telnet` 23, `ftp` 21) are open.
- **Defensive Recommendation**: Disable cleartext protocols and enforce encrypted protocols such as SSH or SFTP.

### 3. `REDOPS-WEB-001`: HTTP Service Exposed
- **Category**: Web Security
- **Default Severity**: Informational
- **Default Confidence**: High
- **Condition**: Triggers when `http` or `https` web services (80, 443, 8080) are open.
- **Defensive Recommendation**: Perform web application vulnerability scanning and verify TLS configurations.

### 4. `REDOPS-INFO-001`: Service Version Information Disclosure
- **Category**: Information Disclosure
- **Default Severity**: Low
- **Default Confidence**: High
- **Condition**: Triggers when software product banners or version numbers are disclosed during reconnaissance.
- **Defensive Recommendation**: Suppress detailed service version banners in server configurations.

### 5. `REDOPS-SURFACE-001`: Large Attack Surface Exposure
- **Category**: Attack Surface
- **Default Severity**: Medium
- **Default Confidence**: High
- **Condition**: Triggers when a host has 3 or more open network ports.
- **Defensive Recommendation**: Review open services and apply host-based firewalls to restrict unnecessary exposure.
