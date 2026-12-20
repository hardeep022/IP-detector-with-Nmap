# Stage 6 Documentation — Attack Surface Visualization & MITRE ATT&CK Mapping

RedOps AI has been upgraded to a Stage 6 architecture incorporating a Cytoscape.js visual graph engine, a curated MITRE ATT&CK educational dataset, automatic rule-to-technique mappings, potential risk path highlighting, a dedicated MITRE register (`/mitre`), and AI attack surface summaries.

---

## 🛠️ 1. Attack Surface Graph Engine Architecture

The attack surface graph visualizes the hierarchical relationships between project scope elements:

$$\text{Project} \longrightarrow \text{Target Host} \longrightarrow \text{Port} \longrightarrow \text{Service} \longrightarrow \text{Finding} \longrightarrow \text{MITRE ATT\&CK Technique}$$

```
[Project Node: Hexagon]
       │
       └──> [Target Node: Ellipse]
                  │
                  └──> [Port Node: Diamond]
                             │
                             └──> [Service Node: Round-Rectangle]
                                        │
                                        └──> [Finding Node: Octagon]
                                                   │
                                                   └──> [Technique Node: Star]
```

### Accessibility & Node Shapes
- **PROJECT**: Hexagon (`#3b82f6`)
- **TARGET**: Ellipse (`#0284c7`)
- **PORT**: Diamond (`#0f766e`)
- **SERVICE**: Round-Rectangle (`#0369a1`)
- **FINDING**: Octagon (`#b91c1c`)
- **TECHNIQUE**: Star (`#d97706`)

---

## 🛡️ 2. Key Features & Modes

1. **Potential Risk Path View**: Highlights nodes and edges leading to Critical and High risk findings. Explicitly labeled **"Potential Risk Path"** (not a confirmed attack path).
2. **Presentation Mode**: Maximize topology canvas, hide sidebar/header, and emphasize executive metrics for college class presentations.
3. **MITRE ATT&CK Register (`/mitre`)**: Displays tactics breakdown, technique details, reference URLs, and mapped findings with explicit disclaimer banner: *"Relevant ATT&CK mapping — not proof that the technique was executed."*
4. **AI Attack Surface Posture Summary**: `POST /api/projects/{project_id}/ai-attack-surface-summary` summarizes key exposures, high-risk nodes, and priorities.

---

## 📡 3. REST API Specification

| Domain | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| **Attack Surface** | GET | `/api/projects/{project_id}/attack-surface/graph` | Cytoscape graph nodes, edges & metadata |
| | POST | `/api/projects/{project_id}/ai-attack-surface-summary` | AI attack surface summary |
| **MITRE ATT&CK** | GET | `/api/projects/{project_id}/mitre` | Aggregated project MITRE statistics & mappings |
| | GET | `/api/mitre/techniques` | List all curated MITRE techniques |
| | GET | `/api/mitre/techniques/{technique_id}` | Technique detail view & mapped findings |
| | GET | `/api/findings/{finding_id}/mitre` | Get technique mappings for finding |
| | POST | `/api/findings/{finding_id}/mitre` | Add technique mapping |
| | DELETE | `/api/findings/{finding_id}/mitre/{mapping_id}` | Remove technique mapping |

---

## 🧪 4. Testing & Verification

Automated test suite `tests/test_stage6_mitre_and_graph.py`:

```powershell
$env:PYTHONPATH="backend"
python -m pytest tests/
```

### Verified Test Cases
- Curated MITRE dataset loading (`test_curated_mitre_dataset`)
- Finding-to-technique mapping creation (`test_finding_to_technique_mapping`)
- Attack Surface graph JSON structure (`test_attack_surface_graph_generation`)
- Duplicate mapping prevention (`test_duplicate_mitre_mapping_prevention`)
