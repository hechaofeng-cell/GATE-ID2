from src.hypothesis import HypothesisValidationResult
from src.schemas import TestCase, TestHypothesis


class TestCaseGenerationError(ValueError):
    """测试假设不能生成测试用例。"""


def create_test_id(hypothesis_id: str) -> str:
    """根据假设编号生成测试用例编号。"""

    if hypothesis_id.startswith("H"):
        return f"T{hypothesis_id[1:]}"

    return f"T-{hypothesis_id}"


def generate_test_case(
    hypothesis: TestHypothesis,
    validation_result: HypothesisValidationResult,
    test_id: str | None = None,
) -> TestCase:
    """
    将通过验证的 TestHypothesis 转换为 TestCase。

    当前只生成结构化测试步骤，不生成可执行测试代码。
    """

    if validation_result.hypothesis_id != hypothesis.hypothesis_id:
        raise TestCaseGenerationError(
            "validation_result 不属于当前测试假设"
        )

    if validation_result.evidence_id != hypothesis.evidence_id:
        raise TestCaseGenerationError(
            "validation_result 的 evidence_id 不一致"
        )

    if not validation_result.is_valid:
        error_message = "；".join(validation_result.errors)

        raise TestCaseGenerationError(
            f"测试假设未通过验证：{error_message}"
        )

    resolved_test_id = (
        test_id or create_test_id(hypothesis.hypothesis_id)
    )

    return TestCase(
        test_id=resolved_test_id,
        hypothesis_id=hypothesis.hypothesis_id,
        name=f"测试假设 {hypothesis.hypothesis_id}",
        setup_steps=[
            f"建立测试前置条件：{hypothesis.precondition}",
        ],
        input_steps=[
            f"发送测试输入：{hypothesis.test_input}",
        ],
        assertions=[
            f"检查预期行为：{hypothesis.expected_result}",
            f"检查缺陷判定条件：{hypothesis.oracle}",
        ],
        cleanup_steps=[],
        framework=None,
        test_code=None,
    )