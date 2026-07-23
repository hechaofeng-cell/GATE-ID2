from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ExecutionStatus(str, Enum):
    """测试流水线允许出现的结果状态。"""

    GENERATION_FAILED = "generation_failed"
    ENVIRONMENT_FAILED = "environment_failed"
    EXECUTION_FAILED = "execution_failed"
    ORACLE_UNREACHABLE = "oracle_unreachable"
    REPRODUCED = "reproduced"
    NOT_REPRODUCED = "not_reproduced"


class ExecutionResult(BaseModel):
    """
    一次测试生成、执行和结果判定的最终记录。
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    test_id: str = Field(
        min_length=1,
        description="测试用例编号",
    )

    hypothesis_id: str = Field(
        min_length=1,
        description="测试假设编号",
    )

    evidence_id: str = Field(
        min_length=1,
        description="原始证据编号",
    )

    status: ExecutionStatus = Field(
        description="测试流水线的最终状态",
    )

    generation_success: bool = Field(
        description="测试代码是否成功生成",
    )

    execution_success: bool = Field(
        description="测试是否成功执行完成",
    )

    oracle_reached: bool = Field(
        description="是否得到了足以进行结果判定的观察数据",
    )

    defect_reproduced: Optional[bool] = Field(
        default=None,
        description="是否复现缺陷；无法判定时为 None",
    )

    expected_result: str = Field(
        min_length=1,
        description="根据测试假设得到的预期结果",
    )

    actual_result: Optional[str] = Field(
        default=None,
        description="测试执行后的实际观察结果",
    )

    return_code: Optional[int] = Field(
        default=None,
        description="测试进程返回码",
    )

    stdout: str = Field(
        default="",
        description="测试进程标准输出",
    )

    stderr: str = Field(
        default="",
        description="测试进程错误输出",
    )

    duration_seconds: Optional[float] = Field(
        default=None,
        ge=0,
        description="测试执行时长，单位为秒",
    )

    error_message: Optional[str] = Field(
        default=None,
        description="测试失败时记录的错误信息",
    )

    @model_validator(mode="after")
    def validate_status_consistency(self) -> "ExecutionResult":
        """
        检查 status 与其他字段是否逻辑一致。
        """

        if self.status == ExecutionStatus.GENERATION_FAILED:
            if self.generation_success:
                raise ValueError(
                    "generation_failed 状态下，"
                    "generation_success 必须为 False"
                )

            if self.execution_success:
                raise ValueError(
                    "测试代码未生成时，execution_success 必须为 False"
                )

        elif self.status == ExecutionStatus.ENVIRONMENT_FAILED:
            if not self.generation_success:
                raise ValueError(
                    "environment_failed 状态要求测试代码已经生成"
                )

            if self.execution_success:
                raise ValueError(
                    "environment_failed 状态下，"
                    "execution_success 必须为 False"
                )

        elif self.status == ExecutionStatus.EXECUTION_FAILED:
            if not self.generation_success:
                raise ValueError(
                    "execution_failed 状态要求测试代码已经生成"
                )

            if self.execution_success:
                raise ValueError(
                    "execution_failed 状态下，"
                    "execution_success 必须为 False"
                )

        elif self.status == ExecutionStatus.ORACLE_UNREACHABLE:
            if not self.generation_success:
                raise ValueError(
                    "oracle_unreachable 状态要求测试代码已经生成"
                )

            if not self.execution_success:
                raise ValueError(
                    "oracle_unreachable 状态要求测试已经执行完成"
                )

            if self.oracle_reached:
                raise ValueError(
                    "oracle_unreachable 状态下，"
                    "oracle_reached 必须为 False"
                )

            if self.defect_reproduced is not None:
                raise ValueError(
                    "oracle 不可达时，defect_reproduced 必须为 None"
                )

        elif self.status == ExecutionStatus.REPRODUCED:
            if not self.generation_success:
                raise ValueError(
                    "reproduced 状态要求测试代码成功生成"
                )

            if not self.execution_success:
                raise ValueError(
                    "reproduced 状态要求测试成功执行"
                )

            if not self.oracle_reached:
                raise ValueError(
                    "reproduced 状态要求 oracle 可达"
                )

            if self.defect_reproduced is not True:
                raise ValueError(
                    "reproduced 状态下，"
                    "defect_reproduced 必须为 True"
                )

        elif self.status == ExecutionStatus.NOT_REPRODUCED:
            if not self.generation_success:
                raise ValueError(
                    "not_reproduced 状态要求测试代码成功生成"
                )

            if not self.execution_success:
                raise ValueError(
                    "not_reproduced 状态要求测试成功执行"
                )

            if not self.oracle_reached:
                raise ValueError(
                    "not_reproduced 状态要求 oracle 可达"
                )

            if self.defect_reproduced is not False:
                raise ValueError(
                    "not_reproduced 状态下，"
                    "defect_reproduced 必须为 False"
                )

        return self