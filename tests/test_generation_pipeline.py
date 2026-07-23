import pytest

from src.hypothesis import (
    HypothesisGenerationDecision,
    HypothesisGenerationError,
    generate_hypothesis,
    validate_hypothesis,
)
from src.schemas import Evidence
from src.test_generation import (
    TestCaseGenerationError,
    generate_test_case,
)


def create_evidence() -> Evidence:
    return Evidence(
        evidence_id="E001",
        source_type="issue",
        source_text=(
            "A DATA frame received after stream closure "
            "is processed unexpectedly."
        ),
        source_location="issue #123",
        target="protocol-implementation-a",
        target_version="v1.0.0",
        precondition="The stream is in the CLOSED state.",
        trigger_input="Send a DATA frame to the closed stream.",
        expected_behavior="Reject the DATA frame.",
        observed_behavior="The DATA payload is processed.",
    )


def test_complete_generation_pipeline() -> None:
    evidence = create_evidence()

    hypothesis = generate_hypothesis(evidence)
    validation_result = validate_hypothesis(
        evidence,
        hypothesis,
    )
    test_case = generate_test_case(
        hypothesis,
        validation_result,
    )

    assert hypothesis.hypothesis_id == "H001"
    assert validation_result.is_valid
    assert test_case.test_id == "T001"
    assert test_case.hypothesis_id == "H001"
    assert test_case.test_code is None


def test_feature_request_is_out_of_scope() -> None:
    evidence = create_evidence().model_copy(
        update={
            "source_text": (
                "Feature request: add support for a new frame."
            )
        }
    )

    with pytest.raises(HypothesisGenerationError) as error:
        generate_hypothesis(evidence)

    assert (
        error.value.decision
        == HypothesisGenerationDecision.OUT_OF_SCOPE
    )


def test_missing_observed_behavior_abstains() -> None:
    evidence = create_evidence().model_copy(
        update={"observed_behavior": None}
    )

    with pytest.raises(HypothesisGenerationError) as error:
        generate_hypothesis(evidence)

    assert (
        error.value.decision
        == HypothesisGenerationDecision.ABSTAIN_UNIDENTIFIABLE
    )


def test_invalid_hypothesis_cannot_generate_test_case() -> None:
    evidence = create_evidence()

    hypothesis = generate_hypothesis(evidence).model_copy(
        update={
            "expected_result": "Accept the DATA frame."
        }
    )

    validation_result = validate_hypothesis(
        evidence,
        hypothesis,
    )

    assert not validation_result.is_valid

    with pytest.raises(TestCaseGenerationError):
        generate_test_case(
            hypothesis,
            validation_result,
        )