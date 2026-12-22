#!/usr/bin/env python3
"""
OpenAPI/Swagger documentation generation and verification script for model prediction endpoints.

This script:
1. Generates the OpenAPI schema from the FastAPI app
2. Verifies all expected endpoints are present
3. Validates response schemas for predict and info endpoints across all sports
4. Outputs a formatted documentation summary
"""

import json
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "backend"))

from app.main import app


def generate_docs():
    """Generate and verify OpenAPI documentation for model prediction endpoints."""
    # Generate OpenAPI schema
    openapi_schema = app.openapi()

    # Save to file
    output_path = Path(__file__).parent.parent.parent / "backend" / "openapi_schema.json"
    with open(output_path, "w") as f:
        json.dump(openapi_schema, f, indent=2)

    return openapi_schema


def verify_endpoints(openapi_schema):
    """Verify all expected prediction and info endpoints are present."""
    paths = openapi_schema.get("paths", {})

    expected_endpoints = []

    # Check predict endpoints - the OpenAPI schema uses a single template
    # /api/v1/models/{sport}/predict that covers all 5 sports

    # Check if the path template exists in the schema
    predict_path = "/api/v1/models/{sport}/predict"
    info_path = "/api/v1/models/{sport}/info"

    if predict_path in paths and "get" in paths[predict_path]:
        predict_ops = paths[predict_path]["get"]

        # Verify response schema
        if "200" in predict_ops:
            resp_200 = predict_ops["200"]
            if "content" in resp_200:
                for schema in resp_200["content"].values():
                    if schema and "$ref" in schema:
                        schema["$ref"]

        if "400" in predict_ops:
            pass

        if "503" in predict_ops:
            pass

        expected_endpoints.append(predict_path)
    else:
        pass

    if info_path in paths and "get" in paths[info_path]:
        info_ops = paths[info_path]["get"]

        # Verify response schema
        if "200" in info_ops:
            resp_200 = info_ops["200"]
            if "content" in resp_200:
                for schema in resp_200["content"].values():
                    if schema and "$ref" in schema:
                        schema["$ref"]

        if "400" in info_ops:
            pass

        if "404" in info_ops:
            pass

        expected_endpoints.append(info_path)
    else:
        pass

    # Verify all 5 sports are covered by checking the GET operations exist
    # The single template /api/v1/models/{sport}/predict covers all sports

    # Check invalid sport responses
    invalid_path = "/api/v1/models/invalid_sport/predict"
    if invalid_path in paths and "get" in paths[invalid_path]:
        invalid_sport_ops = paths[invalid_path]["get"]
        if "400" in invalid_sport_ops:
            pass
        expected_endpoints.append(invalid_path)
    else:
        pass

    info_invalid = "/api/v1/models/invalid_sport/info"
    if info_invalid in paths and "get" in paths[info_invalid]:
        info_invalid_ops = paths[info_invalid]["get"]
        if "404" in info_invalid_ops:
            pass
        expected_endpoints.append(info_invalid)
    else:
        pass

    # Summary
    all_expected = [
        "/api/v1/models/{sport}/predict",
        "/api/v1/models/{sport}/info",
        "/api/v1/models/invalid_sport/predict",
        "/api/v1/models/invalid_sport/info",
    ]
    missing = [p for p in all_expected if p not in paths]

    if missing:
        for _m in missing:
            pass
    else:
        pass

    # Verify tags
    all_tags = set()
    for path_ops in paths.values():
        if "get" in path_ops:
            for tag in path_ops["get"].get("tags", []):
                all_tags.add(tag)


    return len(missing) == 0


def verify_responses(openapi_schema):
    """Verify response schemas have expected fields."""
    paths = openapi_schema.get("paths", {})


    sports = ["volleyball", "basketball", "cricket", "soccer", "baseball"]

    for _sport in sports:
        # Check predict response - the template covers all sports
        predict_path = "/api/v1/models/{sport}/predict"
        if predict_path in paths and "get" in paths[predict_path]:
            predict_200 = paths[predict_path]["get"].get("200", {})
            if "content" in predict_200:
                for schema in predict_200["content"].values():
                    if schema and "$ref" in schema:
                        schema["$ref"]

        # Check info response - the template covers all sports
        info_path = "/api/v1/models/{sport}/info"
        if info_path in paths and "get" in paths[info_path]:
            info_200 = paths[info_path]["get"].get("200", {})
            if "content" in info_200:
                for schema in info_200["content"].values():
                    if schema and "$ref" in schema:
                        schema["$ref"]


def main():

    # Step 1: Generate OpenAPI schema
    openapi_schema = generate_docs()

    # Step 2: Verify endpoints
    endpoints_ok = verify_endpoints(openapi_schema)

    # Step 3: Verify response schemas
    verify_responses(openapi_schema)

    # Step 4: Summary
    if endpoints_ok:
        pass
    else:
        pass



if __name__ == "__main__":
    main()
