from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class EvidenceSourceType(str, Enum):
    """允许使用的证据来源类型。"""

    ISSUE = "issue"
    PAPER = "paper"
    SPECIFICATION = "specification"
    CVE = "cve"
    COMMIT = "commit"
    MANUAL = "manual"


class Evidence(BaseModel):
    """
    一条结构化证据。

    Evidence 是整个流水线的输入。
    它描述证据来自哪里、测试什么对象、
    在什么条件下输入什么，以及正确行为是什么。
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    evidence_id: str = Field(
        min_length=1,
        description="证据唯一编号，例如 E001",
    )

    source_type: EvidenceSourceType = Field(
        description="证据来源类型",
    )

    source_text: str = Field(
        min_length=1,
        description="Issue、论文或规范中的原始证据文本",
    )

    source_location: Optional[str] = Field(
        default=None,
        description="Issue 编号、论文页码、规范章节或 Commit 编号",
    )

    target: str = Field(
        min_length=1,
        description="待测试的协议实现或项目名称",
    )

    target_version: Optional[str] = Field(
        default=None,
        description="待测试版本、标签或 Commit",
    )

    precondition: str = Field(
        min_length=1,
        description="触发测试输入前，目标系统需要处于的状态",
    )

    trigger_input: str = Field(
        min_length=1,
        description="触发问题所需的消息、参数或消息序列",
    )

    expected_behavior: str = Field(
        min_length=1,
        description="根据证据或协议规范，目标实现应表现出的正确行为",
    )

    observed_behavior: Optional[str] = Field(
        default=None,
        description="Issue 或论文中记录的实际错误行为",
    )