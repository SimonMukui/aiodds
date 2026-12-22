---
name: soccer-validation-fix
description: Fixed soccer import in model_validation.py to use ingest_all_soccer_matches
metadata:
  type: project
---

Fixed import statement in `backend/orchestration/model_validation.py` to support soccer in the model validation pipeline.

## Changes Made:
1. Changed import from `ingest_soccer_match` to `ingest_all_soccer_matches` on line 27
2. Updated soccer validation code in `setup_validation_benchmark()` to use `ingest_all_soccer_matches()` directly (lines 853-857)

## Why:
The `model_validation.py` file was importing `ingest_soccer_match` (singular) but needed `ingest_all_soccer_matches` (plural) to match the function that properly ingests multiple soccer matches and returns a list. The single-match function returns `DatasetRecord | None` while the bulk function returns `list[DatasetRecord]`.

## How to apply:
Changes already applied - soccer is now fully supported in the validation benchmark across all 5 sports: basketball, cricket, soccer, baseball, and volleyball.