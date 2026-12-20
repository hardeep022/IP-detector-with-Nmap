# RedOps AI — Attack Surface Graph Methodology

The Attack Surface Visualization Engine renders target relationships using Cytoscape.js.

---

## 🎨 Node & Edge Specification

| Node Type | Visual Shape | Default Color | Description |
| :--- | :--- | :--- | :--- |
| **PROJECT** | Hexagon | `#3b82f6` (Blue) | Top-level project scope container |
| **TARGET** | Ellipse | `#0284c7` (Sky Blue) | Authorized laboratory host / IP address |
| **PORT** | Diamond | `#0f766e` (Teal) | Enumerated TCP/UDP port |
| **SERVICE** | Round-Rectangle | `#0369a1` (Cyan) | Discovered application service banner |
| **FINDING** | Octagon | `#b91c1c` (Red) | Rule or scanner vulnerability observation |
| **TECHNIQUE** | Star | `#d97706` (Amber) | Relevant MITRE ATT&CK technique |

---

## ⚡ Potential Risk Path View

> [!IMPORTANT]
> **SAFETY & ACCURACY DISCLAIMER**
> Potential Risk Path mode highlights graph edges leading to High and Critical severity findings. It is explicitly labeled **"Potential Risk Path"** and does **not** represent a confirmed, executed, or automated attack payload path.
