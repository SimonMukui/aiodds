# AIOdds Error Register

**Created:** 2026-12-21

| ID | Area | Command | Error | Root cause | Fix | Status |
|---|---|---|---|---|---|---|
| ERR-001 | Environment | `uv --version` | uv not installed | No uv installed | **BLOCKER** - uv installation required | Open |
| ERR-002 | API | N/A | AlertFilterParams null access | `filters.alert_type` accessed without null check when `filters: AlertFilterParams = None` | **FIXED** - Added `if filters and` checks in `backend/app/api/v1/alerts.py` | ✅ Fixed |
| ERR-003 | Model Loader | N/A | Model path not found | Models in `artifacts/models/` not detected due to relative path issues | **FIXED** - Added `_find_project_root()` and multi-path lookup in `backend/app/core/model_loader.py` | ✅ Fixed |
| ERR-004 | Documentation | N/A | README.md format outdated | Old test count (204) and sport list format | **FIXED** - Updated with badges, tables, modern format | ✅ Fixed |
| ERR-005 | Soccer Integration | N/A | Missing SoccerConfig | Soccer was not in SportCode enum | **FIXED** - Added SOCCER to SportCode and SportRegistry | ✅ Fixed |

## BLOCKERS

| ID | Description | Impact | Resolution Needed |
|---|---|---|---|
| BL-001 | uv not installed | Cannot run `uv sync --locked`, `uv run` | Install uv (requires user approval) |

## Summary

- **Total Issues:** 5
- **Fixed:** 4
- **Blocked (requires external action):** 1
- **Open:** 1
