from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class TestCase(BaseModel):
    """
    根据 TestHypothesis 生成的最小测试用例。

    TestCase 描述如何准备环境、如何发送输入、
    如何断言结果，以及最终生成的测试代码。
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    test_id: str = Field(
        min_length=1,
        description="测试用例唯一编号，例如 T001",
    )

    hypothesis_id: str = Field(
        min_length=1,
        description="该测试对应的测试假设编号",
    )

    name: str = Field(
        min_length=1,
        description="测试用例名称",
    )

    setup_steps: list[str] = Field(
        default_factory=list,
        description="测试执行前的环境和状态准备步骤",
    )

    input_steps: list[str] = Field(
        min_length=1,
        description="实际发送输入的步骤",
    )

    assertions: list[str] = Field(
        min_length=1,
        description="测试需要执行的断言",
    )

    cleanup_steps: list[str] = Field(
        default_factory=list,
        description="测试完成后的清理步骤",
    )

    framework: Optional[str] = Field(
        default=None,
        description="使用的测试框架，例如 pytest",
    )

    test_code: Optional[str] = Field(
        default=None,
        description="最终生成的可执行测试代码",
    )