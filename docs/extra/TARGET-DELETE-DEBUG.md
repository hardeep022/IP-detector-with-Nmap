# Target Deletion Debugging Report — "Failed to remove target: Network Error"

**Date:** 2026-08-17  
**Issue:** Frontend shows `"Failed to remove target: Network Error"` when attempting to delete a target that has associated findings/scans.  
**Investigation Type:** End-to-End Root Cause Analysis (No code modified)

---

## 1. Trace Summary

```
[ Frontend: TargetsPage.tsx ]
       │
       │ User clicks "Remove Target" button
       ▼
[ api.deleteTarget(targetId) ]
       │
       │ HTTP DELETE http://localhost:8000/api/targets/{target_id}
       ▼
[ FastAPI Backend: delete_target() in app/api/endpoints/targets.py ]
       │
       │ Executes db.delete(target) -> SQLAlchemy triggers cascade deletion:
       │ Target -> Findings -> AIAnalyses (cascade="all, delete-orphan")
       ▼
[ SQLAlchemy ORM Cascade Query ]
       │
       │ SELECT ... ai_analyses.observed_fact, ... FROM ai_analyses WHERE finding_id = ?
       ▼
[ SQLite Database: redops.db ]
       │
       │ CRASH: sqlite3.OperationalError: no such column: ai_analyses.observed_fact
       ▼
[ FastAPI Response: HTTP 500 Internal Server Error ]
       │
       ▼
[ Frontend Alert: "Failed to remove target: Network Error" / "Internal Server Error" ]
```

---

## 2. Answers to Verification Questions

### 1. What frontend function is used by the Delete Target button?
- In [`frontend/src/pages/TargetsPage.tsx`](file:///c:/Users/Amandeep%20Singh/Desktop/projects/ip%20detector/frontend/src/pages/TargetsPage.tsx#L238-L247):
  ```typescript
  api.deleteTarget(activeTarget.id).then(() => {
    setSelectedTargetId(0);
    setStatusMsg(`✓ Target host ${targetHost} removed from scope.`);
    loadTargets();
  }).catch((err) => alert('Failed to remove target: ' + (err.response?.data?.detail || err.message)));
  ```
- Function in [`frontend/src/services/api.ts`](file:///c:/Users/Amandeep%20Singh/Desktop/projects/ip%20detector/frontend/src/services/api.ts#L21):
  ```typescript
  deleteTarget: (id: number) => axios.delete(`${API_BASE_URL}/targets/${id}`)
  ```

### 2. What exact HTTP method and URL does it call?
- **HTTP Method:** `DELETE`
- **URL:** `http://localhost:8000/api/targets/{target_id}`

### 3. What backend route handles the request?
- Defined in [`backend/app/api/endpoints/targets.py`](file:///c:/Users/Amandeep%20Singh/Desktop/projects/ip%20detector/backend/app/api/endpoints/targets.py#L149-L156):
  ```python
  @router.delete("/{target_id}")
  def delete_target(target_id: int, db: Session = Depends(get_db)):
      t = db.query(models.Target).filter(models.Target.id == target_id).first()
      if not t:
          raise HTTPException(status_code=404, detail="Target not found.")
      db.delete(t)
      db.commit()
      return {"status": "success", "message": f"Target {target_id} deleted successfully."}
  ```

### 4. Does that route actually exist?
- **Yes.** It is registered under `/targets` in [`backend/app/api/router.py`](file:///c:/Users/Amandeep%20Singh/Desktop/projects/ip%20detector/backend/app/api/router.py#L12) and mounted at `/api` and `/api/v1` in [`backend/main.py`](file:///c:/Users/Amandeep%20Singh/Desktop/projects/ip%20detector/backend/main.py#L27-L28).

### 5. Is the backend running on the expected localhost port?
- **Yes.** Uvicorn is active on `http://127.0.0.1:8000`.

### 6. Executing DELETE request directly against the backend
- Test on empty target (no findings): Returns `200 OK`.
- Test on target with findings/scans: Returns `HTTP 500 Internal Server Error`.

### 7. Exact HTTP Status and Response Body
- **HTTP Status:** `500 Internal Server Error`
- **Response Body:** `{"detail": "Internal Server Error"}`

### 8. Backend Logs & Exception Traceback
```python
sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) no such column: ai_analyses.observed_fact
[SQL: SELECT ai_analyses.id AS ai_analyses_id, ai_analyses.finding_id AS ai_analyses_finding_id, ... 
      ai_analyses.observed_fact AS ai_analyses_observed_fact, 
      ai_analyses.real_world_example AS ai_analyses_real_world_example, 
      ai_analyses.hypothetical_attack_scenario AS ai_analyses_hypothetical_attack_scenario, 
      ai_analyses.business_impact AS ai_analyses_business_impact, 
      ai_analyses.what_was_not_proven AS ai_analyses_what_was_not_proven 
FROM ai_analyses 
WHERE ? = ai_analyses.finding_id]
```

### 9. Browser / Client Error Behavior
- When the backend throws an unhandled 500 internal server error during database cascade loading, Axios catches the failed HTTP response and triggers the error alert in `TargetsPage.tsx:246`:
  `Failed to remove target: Network Error` (or `Internal Server Error`).

---

## 3. Detailed Root Cause Analysis

In [`backend/app/database/models.py`](file:///c:/Users/Amandeep%20Singh/Desktop/projects/ip%20detector/backend/app/database/models.py#L234-L241), the `AIAnalysis` ORM model defines 5 storytelling and factuality columns:
1. `observed_fact`
2. `real_world_example`
3. `hypothetical_attack_scenario`
4. `business_impact`
5. `what_was_not_proven`

However, in the SQLite database file (`redops.db`), the `ai_analyses` table schema was created earlier without these 5 columns (`PRAGMA table_info(ai_analyses)` confirms only 16 original columns exist). Because SQLite does not automatically alter existing tables when SQLAlchemy models change, the table is missing these columns.

When `db.delete(target)` is called on a target with findings:
1. SQLAlchemy triggers cascade deletion for `Target` -> `Finding` (`cascade="all, delete-orphan"`).
2. For each `Finding`, SQLAlchemy triggers cascade deletion for `AIAnalysis` (`cascade="all, delete-orphan"`).
3. To delete the child `AIAnalysis` records, SQLAlchemy ORM automatically emits a `SELECT` query including all columns defined in `models.AIAnalysis`.
4. SQLite crashes with `no such column: ai_analyses.observed_fact`, causing FastAPI to abort with HTTP 500.

---

## 4. Exact File & Component Responsible

- **Primary Responsible Component:** SQLite Database Schema ([`redops.db`](file:///c:/Users/Amandeep%20Singh/Desktop/projects/ip%20detector/redops.db) — `ai_analyses` table missing columns defined in [`backend/app/database/models.py`](file:///c:/Users/Amandeep%20Singh/Desktop/projects/ip%20detector/backend/app/database/models.py#L234-L240)).

---

## 5. Single Root Cause

**Database schema mismatch (missing columns `observed_fact`, `real_world_example`, `hypothetical_attack_scenario`, `business_impact`, `what_was_not_proven` in SQLite `ai_analyses` table, causing `sqlite3.OperationalError` during SQLAlchemy ORM cascade deletion)**
