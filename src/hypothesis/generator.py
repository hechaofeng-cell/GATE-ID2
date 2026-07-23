from enum import Enum

from src.schemas import Evidence, TestHypothesis


class HypothesisGenerationDecision(str, Enum):
    """无法生成假设时的停止状态。"""

    OUT_OF_SCOPE = "OUT_OF_SCOPE"
    ABSTAIN_UNIDENTIFIABLE = "ABSTAIN_UNIDENTIFIABLE"


class HypothesisGenerationError(ValueError):
    """证据不适合或不足以生成测试假设。"""

    def __init__(
        self,
        decision: HypothesisGenerationDecision,
        message: str,
    ) -> None:
        self.decision = decision
        super().__init__(message)


OUT_OF_SCOPE_MARKERS = (
    "feature request",
    "enhancement request",
    "proposal",
    "future release",
    "would be great if",
    "功能建议",
    "新增功能",
    "未来版本",
    "是否考虑支持",
)


def create_hypothesis_id(evidence_id: str) -> str:
    """根据证据编号生成假设编号。"""

    if evidence_id.startswith("E"):
        return f"H{evidence_id[1:]}"

    return f"H-{evidence_id}"


def is_out_of_scope(source_text: str) -> bool:
    """判断证据是否主要描述功能建议。"""

    normalized_text = source_text.casefold()

    return any(
        marker.casefold() in normalized_text
        for marker in OUT_OF_SCOPE_MARKERS
    )


def generate_hypothesis(
    evidence: Evidence,
    hypothesis_id: str | None = None,
) -> TestHypothesis:
    """
    根据一条 Evidence 生成一个 TestHypothesis。

    当前采用确定性转换，不调用大模型，也不添加证据中
    没有出现的新条件。
    """

    if is_out_of_scope(evidence.source_text):
        raise HypothesisGenerationError(
            decision=HypothesisGenerationDecision.OUT_OF_SCOPE,
            message=(
                f"证据 {evidence.evidence_id} 描述的是功能建议，"
                "不进入缺陷测试生成流程"
            ),
        )

    if evidence.observed_behavior is None:
        raise HypothesisGenerationError(
            decision=(
                HypothesisGenerationDecision.ABSTAIN_UNIDENTIFIABLE
            ),
            message=(
                f"证据 {evidence.evidence_id} 缺少 observed_behavior，"
                "无法构造缺陷判定条件"
            ),
        )

    resolved_id = (
        hypothesis_id or create_hypothesis_id(evidence.evidence_id)
    )

    return TestHypothesis(
        hypothesis_id=resolved_id,
        evidence_id=evidence.evidence_id,
        test_objective=(
            f"验证 {evidence.target} 在给定条件下是否满足预期行为"
        ),
        precondition=evidence.precondition,
        test_input=evidence.trigger_input,
        expected_result=evidence.expected_behavior,
        possible_fault=evidence.observed_behavior,
        observable=(
            "观察目标实现处理测试输入后产生的外部行为"
        ),
        oracle=(
            "如果实际行为与以下错误行为一致，则认为缺陷复现："
            f"{evidence.observed_behavior}；"
            "如果实际行为与以下预期行为一致，则认为缺陷未复现："
            f"{evidence.expected_behavior}"
        ),
        assumptions=[],
    )