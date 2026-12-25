
import json
from copy import deepcopy
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from openapi_spec_validator import validate


BASE_DIR = Path(__file__).resolve().parent
EXAMPLES_DIR = BASE_DIR / "examples"
OPENAPI_PATH = BASE_DIR / "openapi_sample.yaml"


with OPENAPI_PATH.open(encoding="utf-8-sig") as file:
    openapi = yaml.safe_load(file)

validate(openapi)

print("PASS OpenAPI 3.1 specification")

schemas = openapi["components"]["schemas"]


def load_example(filename):
    with (EXAMPLES_DIR / filename).open(
        encoding="utf-8-sig"
    ) as file:
        return json.load(file)


def get_validator(schema_name):
    root_schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "components": {
            "schemas": schemas
        },
        "$ref": f"#/components/schemas/{schema_name}"
    }

    return Draft202012Validator(
        root_schema,
        format_checker=FormatChecker()
    )


def check_valid(name, data, schema_name):
    validator = get_validator(schema_name)
    validator.validate(data)
    print(f"PASS {name}")


def check_invalid(name, data, schema_name):
    validator = get_validator(schema_name)

    if validator.is_valid(data):
        raise AssertionError(
            f"FAIL {name}: invalid data was accepted"
        )

    print(f"PASS {name}: correctly rejected")


print("\n[1] Valid JSON examples")

examples = {
    "building.json": "Building",
    "wall.json": "Wall",
    "inspection.json": "Inspection",
    "image_create_request_min.json": "ImageCreate",
    "image_create_request_full.json": "ImageCreate",
    "image_record_response.json": "ImageRecord",
    "image_record_ai_done.json": "ImageRecord",
}

for filename, schema_name in examples.items():
    check_valid(
        f"{filename} -> {schema_name}",
        load_example(filename),
        schema_name
    )


print("\n[2] Missing GPS")

request = load_example("image_create_request_min.json")
response = load_example("image_record_response.json")

assert "gps_lat" not in request
assert "gps_lon" not in request

check_valid(
    "Request without GPS",
    request,
    "ImageCreate"
)

assert response["gps_lat"] is None
assert response["gps_lon"] is None

check_valid(
    "Response with null GPS",
    response,
    "ImageRecord"
)


print("\n[3] Invalid JSON examples")

bad = deepcopy(request)
del bad["image_license"]
check_invalid(
    "Missing image_license", bad, "ImageCreate"
)

bad = deepcopy(request)
bad["file_name"] = "sample.png"
check_invalid(
    "Invalid file extension", bad, "ImageCreate"
)

bad = deepcopy(request)
bad["wall_code"] = "INVALID-WALL"
check_invalid(
    "Invalid wall_code", bad, "ImageCreate"
)

bad = deepcopy(request)
bad["gps_lat"] = 200
check_invalid(
    "GPS latitude out of range", bad, "ImageCreate"
)

bad = deepcopy(request)
bad["gps_lat"] = ""
check_invalid(
    "GPS latitude is an empty string", bad, "ImageCreate"
)

bad = deepcopy(response)
del bad["gps_lat"]
check_invalid(
    "Missing response GPS field", bad, "ImageRecord"
)

bad = deepcopy(response)
bad["class_name"] = "invalid_class"
check_invalid(
    "Invalid defect class", bad, "ImageRecord"
)

bad = deepcopy(response)
bad["confidence"] = 1.5
check_invalid(
    "Confidence out of range", bad, "ImageRecord"
)

bad = deepcopy(response)
bad["status"] = "INVALID_STATUS"
check_invalid(
    "Invalid status", bad, "ImageRecord"
)

bad = deepcopy(response)
bad["file_size_kb"] = 20481
check_invalid(
    "File too large", bad, "ImageRecord"
)

bad = deepcopy(request)
bad["distance_to_wall_m"] = -1
check_invalid(
    "Negative distance to wall", bad, "ImageCreate"
)

unknown = deepcopy(response)
unknown["class_name"] = "unknown"
check_valid(
    "Unknown classification label", unknown, "ImageRecord"
)

print("\nALL TESTS PASSED")
