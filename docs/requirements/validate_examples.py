
import json
import re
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

RAG_DIR = BASE_DIR.parents[1] / "rag"
REPORT_PATH = RAG_DIR / "schemas/report_schema.json"
SOURCE_PATH = RAG_DIR / "knowledge_base/guidelines/sources.md"
report_schema = json.loads(REPORT_PATH.read_text(encoding="utf-8-sig"))
Draft202012Validator.check_schema(report_schema)
source_ids = set(re.findall(
    r"^\|[ \t]*(SRC-[0-9]{3})[ \t]*\|",
    SOURCE_PATH.read_text(encoding="utf-8-sig"), re.MULTILINE
))

validate(openapi, base_uri=OPENAPI_PATH.as_uri())

print("PASS OpenAPI 3.1 specification")

# Resolve the local P4 reference for the standalone JSON Schema validator.
schemas = deepcopy(openapi["components"]["schemas"])
parts = schemas["RagReport"]["allOf"]
if parts[0] != {"$ref": "../../rag/schemas/report_schema.json"}:
    raise ValueError("Unexpected report schema reference")
parts[0] = report_schema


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


def check_links(record):
    """Check cross-field and catalogue rules beyond the JSON schema."""
    report = record.get("rag_report")
    if report is None:
        return
    if report.get("image_id", record["image_id"]) != record["image_id"]:
        raise ValueError("image_id mismatch")
    if report["severity"] != record["severity"]:
        raise ValueError("severity mismatch")
    missing = set(report["sources"]) - source_ids
    if missing:
        raise ValueError(f"Unknown sources: {sorted(missing)}")


def check_report(name, record, expected_error=None):
    get_validator("ImageRecord").validate(record)
    try:
        check_links(record)
    except ValueError as error:
        if not expected_error or str(error) != expected_error:
            raise
        print(f"PASS {name}: correctly rejected")
        return
    if expected_error:
        raise AssertionError(f"FAIL {name}: invalid links accepted")
    print(f"PASS {name}")


print("\n[4] API and RAG contract")
record = load_example("image_record_rag.json")
report = record["rag_report"]
check_report("image_record_rag.json -> ImageRecord + P4", record)
check_report("Pending RAG report", dict(response, rag_report=None))


def with_report(**changes):
    return dict(record, rag_report={**report, **changes})


no_id = deepcopy(record)
del no_id["rag_report"]["image_id"]
check_report("Optional nested image_id", no_id)
check_report("Measured width", with_report(measurement_status="measured", width_mm=0.3))
check_report("Width not applicable", with_report(measurement_status="not_applicable"))
for index, sample in enumerate(report_schema["examples"], 1):
    # Standalone P4 sample identifiers are not API UUIDs.
    Draft202012Validator(report_schema).validate(sample)
    if not set(sample["sources"]) <= source_ids:
        raise ValueError(f"Unknown source in P4 example {index}")
    print(f"PASS P4 example {index} and source IDs")

for name, changes in [
    ("Numeric report confidence", {"confidence": 0.82}),
    ("Blank report confidence", {"confidence": " "}),
    ("Empty sources", {"sources": []}),
    ("Duplicate sources", {"sources": ["SRC-004", "SRC-004"]}),
    ("Invalid source format", {"sources": ["004"]}),
    ("Unknown without review", {"review_required": False}),
    ("Missing scale with width", {"width_mm": 0.3}),
    ("Missing scale with severity", {"severity": "high"}),
    ("Measured without width", {"measurement_status": "measured"}),
    ("Nonpositive width", {"measurement_status": "measured", "width_mm": 0}),
    ("Not applicable with width", {"measurement_status": "not_applicable", "width_mm": 1}),
    ("Invalid nested UUID", {"image_id": "IMG-001"}),
    ("Extra report property", {"extra": True}),
]:
    check_invalid(name, with_report(**changes), "ImageRecord")

for field in (*report_schema["required"], "measurement_status", "width_mm"):
    bad = deepcopy(record)
    del bad["rag_report"][field]
    check_invalid(f"Missing report {field}", bad, "ImageRecord")

check_invalid("Text YOLO score", dict(record, confidence="high"), "ImageRecord")
check_invalid("Invalid severity", dict(record, severity="extreme"), "ImageRecord")
check_invalid("Client supplies report", dict(request, rag_report=report), "ImageCreate")
check_report("Different UUID", with_report(image_id="00000000-0000-4000-8000-000000000001"),
             "image_id mismatch")
check_report("Different severity", dict(record, severity="low"), "severity mismatch")
check_report("No severity with report", dict(record, severity=None), "severity mismatch")
check_report("Unlisted source", with_report(sources=["SRC-999"]), "Unknown sources: ['SRC-999']")

print("\nALL TESTS PASSED")
