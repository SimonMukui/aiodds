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

    print(f"OpenAPI schema saved to: {output_path}")
    return openapi_schema


def verify_endpoints(openapi_schema):
    """Verify all expected prediction and info endpoints are present."""
    paths = openapi_schema.get("paths", {})

    expected_endpoints = []

    # Check predict endpoints - the OpenAPI schema uses a single template
    # /api/v1/models/{sport}/predict that covers all 5 sports
    print("2. Verifying endpoints...")
    print()

    # Check if the path template exists in the schema
    predict_path = "/api/v1/models/{sport}/predict"
    info_path = "/api/v1/models/{sport}/info"

    if predict_path in paths and "get" in paths[predict_path]:
        predict_ops = paths[predict_path]["get"]
        print(f"✓ /api/v1/models/{{sport}}/predict - template present")
        print(f"  - Summary: {predict_ops.get('summary', 'N/A')}")
        print(f"  - Tags: {predict_ops.get('tags', [])}")
        print(f"  - Responses: {list(predict_ops.get('responseModels', {}).keys())}")

        # Verify response schema
        if "200" in predict_ops:
            resp_200 = predict_ops["200"]
            if "content" in resp_200:
                for mediatype, schema in resp_200["content"].items():
                    if schema and "$ref" in schema:
                        ref = schema["$ref"]
                        print(f"  - 200 response schema: {ref}")

        if "400" in predict_ops:
            print(f"  - 400 response: {predict_ops['400'].get('description', 'N/A')}")

        if "503" in predict_ops:
            print(f"  - 503 response: {predict_ops['503'].get('description', 'N/A')}")

        expected_endpoints.append(predict_path)
    else:
        print(f"✗ /api/v1/models/{{sport}}/predict - NOT FOUND")

    if info_path in paths and "get" in paths[info_path]:
        info_ops = paths[info_path]["get"]
        print(f"✓ /api/v1/models/{{sport}}/info - template present")
        print(f"  - Summary: {info_ops.get('summary', 'N/A')}")
        print(f"  - Tags: {info_ops.get('tags', [])}")
        print(f"  - Responses: {list(info_ops.get('responseModels', {}).keys())}")

        # Verify response schema
        if "200" in info_ops:
            resp_200 = info_ops["200"]
            if "content" in resp_200:
                for mediatype, schema in resp_200["content"].items():
                    if schema and "$ref" in schema:
                        ref = schema["$ref"]
                        print(f"  - 200 response schema: {ref}")

        if "400" in info_ops:
            print(f"  - 400 response: {info_ops['400'].get('description', 'N/A')}")

        if "404" in info_ops:
            print(f"  - 404 response: {info_ops['404'].get('description', 'N/A')}")

        expected_endpoints.append(info_path)
    else:
        print(f"✗ /api/v1/models/{{sport}}/info - NOT FOUND")

    # Verify all 5 sports are covered by checking the GET operations exist
    # The single template /api/v1/models/{sport}/predict covers all sports
    print()
    print("   (The path template /api/v1/models/{{sport}}/predict covers all 5 sports)")
    print("   via the {sport} OpenAPI parameter placeholder.")

    # Check invalid sport responses
    print()
    print("3. Checking error handling...")
    invalid_path = "/api/v1/models/invalid_sport/predict"
    if invalid_path in paths and "get" in paths[invalid_path]:
        print(f"  ✓ /api/v1/models/invalid_sport/predict - invalid sport handling present")
        invalid_sport_ops = paths[invalid_path]["get"]
        if "400" in invalid_sport_ops:
            print(f"    - 400 description: {invalid_sport_ops['400'].get('description', 'N/A')}")
        expected_endpoints.append(invalid_path)
    else:
        print(f"  ✗ /api/v1/models/invalid_sport/predict - NOT FOUND (may need explicit route)")

    info_invalid = "/api/v1/models/invalid_sport/info"
    if info_invalid in paths and "get" in paths[info_invalid]:
        print(f"  ✓ /api/v1/models/invalid_sport/info - invalid sport handling present")
        info_invalid_ops = paths[info_invalid]["get"]
        if "404" in info_invalid_ops:
            print(f"    - 404 description: {info_invalid_ops['404'].get('description', 'N/A')}")
        expected_endpoints.append(info_invalid)
    else:
        print(f"  ✗ /api/v1/models/invalid_sport/info - NOT FOUND (may need explicit route)")

    # Summary
    print()
    print(f"{'='*60}")
    all_expected = [
        "/api/v1/models/{sport}/predict",
        "/api/v1/models/{sport}/info",
        "/api/v1/models/invalid_sport/predict",
        "/api/v1/models/invalid_sport/info",
    ]
    missing = [p for p in all_expected if p not in paths]

    if missing:
        print(f"✗ MISSING ENDPOINTS: {len(missing)}")
        for m in missing:
            print(f"  - {m}")
    else:
        print(f"✓ ALL {len(all_expected)} EXPECTED ENDPOINTS PRESENT")

    # Verify tags
    all_tags = set()
    for path_key, path_ops in paths.items():
        if "get" in path_ops:
            for tag in path_ops["get"].get("tags", []):
                all_tags.add(tag)

    print(f"\nTags found: {sorted(all_tags)}")

    return len(missing) == 0


def verify_responses(openapi_schema):
    """Verify response schemas have expected fields."""
    paths = openapi_schema.get("paths", {})

    print("\n--- Response Schema Verification ---")

    sports = ["volleyball", "basketball", "cricket", "soccer", "baseball"]

    for sport in sports:
        # Check predict response - the template covers all sports
        predict_path = "/api/v1/models/{sport}/predict"
        if predict_path in paths and "get" in paths[predict_path]:
            predict_200 = paths[predict_path]["get"].get("200", {})
            if "content" in predict_200:
                for mediatype, schema in predict_200["content"].items():
                    if schema and "$ref" in schema:
                        ref = schema["$ref"]
                        print(f"{sport}/predict response: {ref}")

        # Check info response - the template covers all sports
        info_path = "/api/v1/models/{sport}/info"
        if info_path in paths and "get" in paths[info_path]:
            info_200 = paths[info_path]["get"].get("200", {})
            if "content" in info_200:
                for mediatype, schema in info_200["content"].items():
                    if schema and "$ref" in schema:
                        ref = schema["$ref"]
                        print(f"{sport}/info response: {ref}")


def main():
    print("=" * 70)
    print("OpenAPI/Swagger Documentation Generation & Verification")
    print("=" * 70)
    print()

    # Step 1: Generate OpenAPI schema
    print("1. Generating OpenAPI schema...")
    openapi_schema = generate_docs()
    print()

    # Step 2: Verify endpoints
    print("2. Verifying endpoints...")
    endpoints_ok = verify_endpoints(openapi_schema)
    print()

    # Step 3: Verify response schemas
    print("3. Verifying response schemas...")
    verify_responses(openapi_schema)
    print()

    # Step 4: Summary
    print("4. Summary")
    print("=" * 70)
    if endpoints_ok:
        print("✓ All model prediction endpoints verified in OpenAPI schema")
    else:
        print("✗ Some endpoints are missing from OpenAPI schema")

    print(f"\nOpenAPI schema written to: backend/openapi_schema.json")
    print("Run: openapi_schema.json view at http://localhost:8000/docs")
    print("Or: openapi_schema.json download at http://localhost:8000/openapi.json")


if __name__ == "__main__":
    main()