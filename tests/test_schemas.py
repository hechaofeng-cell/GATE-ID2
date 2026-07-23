from pydantic import ValidationError

from src.schemas import (
    Evidence,
    EvidenceSourceType,
    ExecutionResult,
    ExecutionStatus,
    TestHypothesis as HypothesisSchema,
    TestCase as TestCaseSchema,
)


def create_example_evidence() -> Evidence:
    return Evidence(
        evidence_id="E001",
        source_type=EvidenceSourceType.ISSUE,
        source_text=(
            "When a DATA frame is received after the stream is closed, "
            "the implementation processes the payload unexpectedly."
        ),
        source_location="issue #123",
        target="protocol-implementation-a",
        target_version="v1.0.0",
        precondition="The protocol stream is in the CLOSED state.",
        trigger_input="Send a valid DATA frame to the closed stream.",
        expected_behavior="Reject the DATA frame with PROTOCOL_ERROR.",
        observed_behavior="The DATA payload is processed.",
    )


def create_example_hypothesis() -> HypothesisSchema:
    return HypothesisSchema(
        hypothesis_id="H001",
        evidence_id="E001",
        test_objective=(
            "Verify how the implementation handles a DATA frame "
            "received after stream closure."
        ),
        precondition="Create a protocol stream and move it to CLOSED.",
        test_input="Send one valid DATA frame to the closed stream.",
        expected_result="The implementation returns PROTOCOL_ERROR.",
        possible_fault="The implementation processes the DATA payload.",
        observable="Returned error code and server processing logs.",
        oracle=(
            "The defect is reproduced if PROTOCOL_ERROR is not returned "
            "or if the DATA payload is processed."
        ),
        assumptions=[
            "The test framework can confirm that the stream is closed."
        ],
    )


def create_example_test_case() -> TestCaseSchema:
    return TestCaseSchema(
        test_id="T001",
        hypothesis_id="H001",
        name="Send DATA frame after stream closure",
        setup_steps=[
            "Start the target implementation.",
            "Create a protocol connection.",
            "Create a stream.",
            "Close the stream.",
        ],
        input_steps=[
            "Send one valid DATA frame to the closed stream.",
        ],
        assertions=[
            "Confirm that PROTOCOL_ERROR is returned.",
            "Confirm that the DATA payload is not processed.",
        ],
        cleanup_steps=[
            "Close the protocol connection.",
            "Stop the target implementation.",
        ],
        framework="pytest",
        test_code=None,
    )


def create_example_execution_result() -> ExecutionResult:
    return ExecutionResult(
        test_id="T001",
        hypothesis_id="H001",
        evidence_id="E001",
        status=ExecutionStatus.REPRODUCED,
        generation_success=True,
        execution_success=True,
        oracle_reached=True,
        defect_reproduced=True,
        expected_result="The implementation returns PROTOCOL_ERROR.",
        actual_result="The implementation processed the DATA payload.",
        return_code=0,
        stdout="DATA payload processed",
        stderr="",
        duration_seconds=1.25,
        error_message=None,
    )


def test_evidence_schema() -> None:
    evidence = create_example_evidence()

    assert evidence.evidence_id == "E001"
    assert evidence.source_type == EvidenceSourceType.ISSUE
    assert evidence.target == "protocol-implementation-a"


def test_hypothesis_schema() -> None:
    hypothesis = create_example_hypothesis()

    assert hypothesis.hypothesis_id == "H001"
    assert hypothesis.evidence_id == "E001"
    assert len(hypothesis.assumptions) == 1


def test_test_case_schema() -> None:
    test_case = create_example_test_case()

    assert test_case.test_id == "T001"
    assert test_case.hypothesis_id == "H001"
    assert len(test_case.input_steps) == 1
    assert len(test_case.assertions) == 2


def test_execution_result_schema() -> None:
    result = create_example_execution_result()

    assert result.status == ExecutionStatus.REPRODUCED
    assert result.defect_reproduced is True
    assert result.execution_success is True


def test_unknown_field_is_rejected() -> None:
    try:
        Evidence(
            evidence_id="E002",
            source_type=EvidenceSourceType.ISSUE,
            source_text="Example issue text.",
            target="implementation-a",
            precondition="Connection is established.",
            trigger_input="Send invalid input.",
            expected_behavior="Reject the input.",
            unknown_field="This field is not allowed.",
        )
    except ValidationError:
        return

    raise AssertionError("未定义字段应该被 Pydantic 拒绝")


def test_invalid_execution_result_is_rejected() -> None:
    try:
        ExecutionResult(
            test_id="T002",
            hypothesis_id="H002",
            evidence_id="E002",
            status=ExecutionStatus.REPRODUCED,
            generation_success=True,
            execution_success=False,
            oracle_reached=True,
            defect_reproduced=True,
            expected_result="Return an error.",
        )
    except ValidationError:
        return

    raise AssertionError("逻辑矛盾的执行结果应该被拒绝")


def main() -> None:
    test_evidence_schema()
    test_hypothesis_schema()
    test_test_case_schema()
    test_execution_result_schema()
    test_unknown_field_is_rejected()
    test_invalid_execution_result_is_rejected()

    print("All schema tests passed.")

    evidence = create_example_evidence()
    hypothesis = create_example_hypothesis()
    test_case = create_example_test_case()
    result = create_example_execution_result()

    print("\nEvidence:")
    print(evidence.model_dump_json(indent=2))

    print("\nTest hypothesis:")
    print(hypothesis.model_dump_json(indent=2))

    print("\nTest case:")
    print(test_case.model_dump_json(indent=2))

    print("\nExecution result:")
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()