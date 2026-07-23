from pathlib import Path

from src.data import load_evidence_file


PROJECT_ROOT = Path(__file__).resolve().parent
EVIDENCE_FILE = PROJECT_ROOT / "data" / "evidence.jsonl"


def main() -> None:
    evidence_list = load_evidence_file(EVIDENCE_FILE)

    print(f"Successfully loaded {len(evidence_list)} evidence item(s).")

    for evidence in evidence_list:
        print()
        print(f"Evidence ID: {evidence.evidence_id}")
        print(f"Source type: {evidence.source_type.value}")
        print(f"Target: {evidence.target}")
        print(f"Precondition: {evidence.precondition}")
        print(f"Trigger input: {evidence.trigger_input}")
        print(f"Expected behavior: {evidence.expected_behavior}")


if __name__ == "__main__":
    main()