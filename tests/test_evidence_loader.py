import json
from pathlib import Path
from tempfile import TemporaryDirectory

from src.data import (
    EvidenceLoadError,
    load_evidence_file,
    load_one_evidence,
)
from src.schemas import EvidenceSourceType


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_FILE = PROJECT_ROOT / "data" / "evidence.jsonl"


def test_load_real_evidence_file() -> None:
    evidence_list = load_evidence_file(EVIDENCE_FILE)

    assert len(evidence_list) >= 1

    first_evidence = evidence_list[0]

    assert first_evidence.evidence_id == "E001"
    assert first_evidence.source_type == EvidenceSourceType.ISSUE
    assert first_evidence.precondition
    assert first_evidence.trigger_input
    assert first_evidence.expected_behavior


def test_load_one_evidence() -> None:
    evidence = load_one_evidence(
        file_path=EVIDENCE_FILE,
        evidence_id="E001",
    )

    assert evidence.evidence_id == "E001"
    assert evidence.target == "protocol-implementation-a"


def test_invalid_json_is_rejected() -> None:
    with TemporaryDirectory() as temporary_directory:
        test_file = Path(temporary_directory) / "invalid.jsonl"

        test_file.write_text(
            '{"evidence_id": "E001"\n',
            encoding="utf-8",
        )

        try:
            load_evidence_file(test_file)
        except EvidenceLoadError:
            return

        raise AssertionError("非法 JSON 应该被拒绝")


def test_missing_required_field_is_rejected() -> None:
    invalid_evidence = {
        "evidence_id": "E002",
        "source_type": "issue",
        "source_text": "Example issue.",
        "target": "implementation-a",
        "precondition": "Connection is established.",
        "trigger_input": "Send a malformed message."
        # 缺少 expected_behavior
    }

    with TemporaryDirectory() as temporary_directory:
        test_file = Path(temporary_directory) / "missing_field.jsonl"

        test_file.write_text(
            json.dumps(invalid_evidence),
            encoding="utf-8",
        )

        try:
            load_evidence_file(test_file)
        except EvidenceLoadError:
            return

        raise AssertionError("缺少必填字段的证据应该被拒绝")


def test_duplicate_evidence_id_is_rejected() -> None:
    evidence = {
        "evidence_id": "E003",
        "source_type": "issue",
        "source_text": "Example issue.",
        "source_location": "issue #3",
        "target": "implementation-a",
        "target_version": "v1.0.0",
        "precondition": "Connection is established.",
        "trigger_input": "Send a malformed message.",
        "expected_behavior": "Reject the malformed message.",
        "observed_behavior": "The message is accepted.",
    }

    with TemporaryDirectory() as temporary_directory:
        test_file = Path(temporary_directory) / "duplicate.jsonl"

        content = "\n".join(
            [
                json.dumps(evidence),
                json.dumps(evidence),
            ]
        )

        test_file.write_text(
            content,
            encoding="utf-8",
        )

        try:
            load_evidence_file(test_file)
        except EvidenceLoadError:
            return

        raise AssertionError("重复 evidence_id 应该被拒绝")


def test_unknown_evidence_id_is_rejected() -> None:
    try:
        load_one_evidence(
            file_path=EVIDENCE_FILE,
            evidence_id="E999",
        )
    except EvidenceLoadError:
        return

    raise AssertionError("不存在的 evidence_id 应该被拒绝")


def main() -> None:
    test_load_real_evidence_file()
    test_load_one_evidence()
    test_invalid_json_is_rejected()
    test_missing_required_field_is_rejected()
    test_duplicate_evidence_id_is_rejected()
    test_unknown_evidence_id_is_rejected()

    evidence_list = load_evidence_file(EVIDENCE_FILE)

    print("All evidence loader tests passed.")
    print(f"Loaded evidence count: {len(evidence_list)}")

    for evidence in evidence_list:
        print()
        print(evidence.model_dump_json(indent=2))


if __name__ == "__main__":
    main()