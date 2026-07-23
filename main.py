from pathlib import Path

from src.data import load_evidence_file
from src.hypothesis import (
    HypothesisGenerationError,
    generate_hypothesis,
    validate_hypothesis,
)
from src.test_generation import generate_test_case


PROJECT_ROOT = Path(__file__).resolve().parent
EVIDENCE_FILE = (
    PROJECT_ROOT
    / "data"
    / "evidence_swe_bench.jsonl"
)


def main() -> None:
    evidence_list = load_evidence_file(EVIDENCE_FILE)

    print(f"成功加载 {len(evidence_list)} 条证据")

    for evidence in evidence_list:
        print()
        print(f"Evidence ID: {evidence.evidence_id}")

        try:
            hypothesis = generate_hypothesis(evidence)
        except HypothesisGenerationError as exc:
            print(f"Decision: {exc.decision.value}")
            print(f"Reason: {exc}")
            continue

        validation_result = validate_hypothesis(
            evidence=evidence,
            hypothesis=hypothesis,
        )

        if not validation_result.is_valid:
            print("Decision: ABSTAIN_UNIDENTIFIABLE")
            print(
                "Reason: "
                + "；".join(validation_result.errors)
            )
            continue

        test_case = generate_test_case(
            hypothesis=hypothesis,
            validation_result=validation_result,
        )

        print(f"Hypothesis ID: {hypothesis.hypothesis_id}")
        print("Hypothesis validation: VALID")
        print(f"Test case ID: {test_case.test_id}")
        print(test_case.model_dump_json(indent=2))


if __name__ == "__main__":
    main()