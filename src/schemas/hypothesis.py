from pydantic import BaseModel, ConfigDict, Field


class TestHypothesis(BaseModel):
    """
    根据一条 Evidence 生成的可测试假设。

    它不是测试代码，而是对测试目标、输入、预期结果
    和缺陷判定方式的结构化描述。
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    hypothesis_id: str = Field(
        min_length=1,
        description="测试假设唯一编号，例如 H001",
    )

    evidence_id: str = Field(
        min_length=1,
        description="该假设对应的证据编号",
    )

    test_objective: str = Field(
        min_length=1,
        description="该测试希望验证的具体行为",
    )

    precondition: str = Field(
        min_length=1,
        description="执行测试前需要建立的协议状态或环境",
    )

    test_input: str = Field(
        min_length=1,
        description="测试过程中实际发送的输入",
    )

    expected_result: str = Field(
        min_length=1,
        description="符合协议规范时应出现的结果",
    )

    possible_fault: str = Field(
        min_length=1,
        description="目标实现可能出现的错误行为",
    )

    observable: str = Field(
        min_length=1,
        description="执行测试时可以直接观察的输出",
    )

    oracle: str = Field(
        min_length=1,
        description="判定缺陷是否成功复现的明确条件",
    )

    assumptions: list[str] = Field(
        default_factory=list,
        description="生成假设时依赖但证据中未明确说明的条件",
    )