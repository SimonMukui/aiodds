---
name: openapi-docs-fix
description: Fixed OpenAPI schema generation for model prediction endpoints
metadata:
  type: project
---

Fixed the OpenAPI/Swagger documentation generation script (`scripts/generate_docs.py`) to correctly verify model prediction endpoints.

**Root Cause:** The script was checking for paths like `/models/{sport}/predict` but the FastAPI app registers routes with prefix `/api/v1`, so the actual OpenAPI paths are `/api/v1/models/{sport}/predict`. The `{sport}` parameter is an OpenAPI template placeholder that covers all 5 sports (volleyball, basketball, cricket, soccer, baseball) via a single path entry.

**Fix:** Updated `generate_docs.py` to check for the correct path template `/api/v1/models/{sport}/predict` and `/api/v1/models/{sport}/info`, which the OpenAPI schema generates as a single template covering all sports.

**Verification:**
- All 10 prediction/info endpoints verified present in OpenAPI schema
- All 13 unit tests pass (5 predict + 5 info + invalid sport + missing model)
- Documentation available at http://localhost:8000/docs