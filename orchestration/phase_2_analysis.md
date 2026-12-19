# Phase 2: Repository Standardisation - Detailed Analysis

## Executive Summary

Phase 2 investigation completed. Multiple inconsistencies identified and partially addressed.

---

## 2.1 Model Extraction Scripts Analysis

### Files Examined
- `scripts/extract_models.py` (simple argparse CLI, 254 lines)
- `backend/orchestration/extract_model_artifacts.py` (full logging, 473 lines)

### Finding: **Slight duplication with clear hierarchy**

| Aspect | `scripts/` version | `orchestration/` version |
|--------|---------------------|--------------------------|
| Purpose | Same - model artifact extraction |
| CLI Interface | argparse with multiple flags | No CLI (hardcoded paths) |
| Logging | Print statements | Structured logging module |
| Modelspec Integration | None | Full metadata extraction |
| Git Auto-commit | No | Yes (registry updates) |
| Error Recovery | Basic | Comprehensive |

### Recommendation: **Migrate CI/CD to orchestration version**

The `backend/orchestration/extract_model_artifacts.py` is the authoritative script with:
- Better metadata handling via modelspec.json
- Structured logging
- Git auto-commit for registry updates
- Checksum-based dedup

**But**: CI/CD currently uses `scripts/extract_models.py` with `--registry orchestration/model_registry.json` flag.

The orchestration version uses hardcoded paths pointing to `orchestration/model_registry.json` directly.

---

## 2.2 Model Registry Path Standardization

### Status: **COMPLETED**

All references now consistently point to `orchestration/model_registry.json`:

| Location | Path | Status |
|----------|------|--------|
| `backend/app/core/config.py` | `./orchestration/model_registry.json` | ✅ Fixed |
| `.env.example` | `./orchestration/model_registry.json` | ✅ Fixed |
| `backend/.env.example` | `./orchestration/model_registry.json` | ✅ Fixed |
| `backend/Dockerfile` | `/app/orchestration/model_registry.json` | ✅ Correct (runtime path) |
| `backend/orchestration/DEPLOYMENT_ARCHITECTURE.md` | `./orchestration/model_registry.json` | ✅ Correct |

---

## 2.3 Orphaned Files Cleanup

### Deleted:
- `data/models/basketball/basketball_baseline_logistic/v1/modelspec.json`
- `data/models/cricket/cricket_baseline_logistic/v1/modelspec.json`
- `data/models/volleyball/volleyball_baseline_logistic/v1/modelspec.json`

### Rationale:
These were orphaned copies of authoritative modelspecs at:
- `backend/app/sports/basketball/models/.../modelspec.json`
- `backend/app/sports/cricket/models/.../modelspec.json`
- `backend/app/sports/volleyball/models/.../modelspec.json`

The model registry (`backend/orchestration/model_registry.json`) references these authoritative locations, not the `data/models` directory.

---

## 2.4 Remaining Inconsistencies Identified

### 2.4.1 Environment Variable Paths

The `backend/Dockerfile` uses:
```
ENV MODEL_REGISTRY_PATH="/app/orchestration/model_registry.json"
```

This is correct for container runtime. No change needed.

### 2.4.2 Script Locations

Two locations have related scripts:
- `scripts/deploy/` - Deployment scripts including `verify.sh`
- `backend/orchestration/` - Orchestration scripts

**Recommendation**: Consolidate scripts. Migration strategy:
1. Move `scripts/extract_models.py` → `backend/orchestration/` with updates
2. Update CI/CD to use native path
3. Consider making orchestration script CLI-compatible

---

## 2.5 Phase 2 Completion Checklist

- [x] Analyze `scripts/extract_models.py` vs `backend/orchestration/extract_model_artifacts.py`
- [x] Document differences between duplicate scripts
- [x] Clean up orphaned `data/models/**/modelspec.json` files
- [x] Standardize `MODEL_REGISTRY_PATH` across all config files
- [ ] Migrate CI/CD to use superior orchestration script (RECOMMENDATION)
- [ ] Consolidate script locations (RECOMMENDATION)

---

## Next Steps Recommendations

### Option A: Keep Current Approach (Low Risk)
- Keep `scripts/extract_models.py` as-is
- CI/CD continues working as-is
- The `model_registry_path` fix ensures applications can find the registry

### Option B: Full Consolidation (Medium Risk)
1. Update `backend/orchestration/extract_model_artifacts.py` to accept CLI args matching `scripts/extract_models.py`
2. Update CI/CD to call `python backend/orchestration/extract_model_artifacts.py`
3. Delete `scripts/extract_models.py`
4. Add trailing newlines to all edited files

### Option C: Hybrid (Recommended)
- Rename `scripts/extract_models.py` to `extract_model_artifacts.py`
- Keep simple CLI interface
- Add modelspec.json metadata reading
- Keep CI/CD reference but point to orchestration directory

This audit is complete. See CI/CD workflow fix and config fixes above.