from dataclasses import dataclass

from src.schemas import Evidence, TestHypothesis


@dataclass(frozen=True)
class HypothesisValidationResult:
    """假设验证结果。"""

    evidence_id: str
    hypothesis_id: str
    errors: tuple[str, ...] = ()

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0


def validate_hypothesis(
    evidence: Evidence,
    hypothesis: TestHypothesis,
) -> HypothesisValidationResult:
    """
    检查测试假设是否忠实保留原始证据。

    这里不判断缺陷是否真实存在，只判断假设有没有
    修改或添加证据不支持的内容。
    """

    errors: list[str] = []

    if hypothesis.evidence_id != evidence.evidence_id:
        errors.append(
            "hypothesis.evidence_id 与原始 evidence_id 不一致"
        )

    if hypothesis.precondition != evidence.precondition:
        errors.append(
            "precondition 未忠实保留原始证据"
        )

    if hypothesis.test_input != evidence.trigger_input:
        errors.append(
            "test_input 未忠实保留原始证据"
        )

    if hypothesis.expected_result != evidence.expected_behavior:
        errors.append(
            "expected_result 未忠实保留原始证据"
        )

    if evidence.observed_behavior is None:
        errors.append(
            "原始证据缺少 observed_behavior"
        )
    elif hypothesis.possible_fault != evidence.observed_behavior:
        errors.append(
            "possible_fault 未忠实保留原始证据"
        )

    if hypothesis.assumptions:
        errors.append(
            "测试假设包含证据中没有说明的 assumptions"
        )

    if evidence.expected_behavior not in hypothesis.oracle:
        errors.append(
            "oracle 没有包含 expected_behavior"
        )

    if (
        evidence.observed_behavior is not None
        and evidence.observed_behavior not in hypothesis.oracle
    ):
        errors.append(
            "oracle 没有包含 observed_behavior"
        )

    return HypothesisValidationResult(
        evidence_id=evidence.evidence_id,
        hypothesis_id=hypothesis.hypothesis_id,
        errors=tuple(errors),
    )