from __future__ import annotations

import json
import sys
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.execution import (
    DockerCommandResult,
    build_image,
    ensure_docker_available,
    run_test_container,
)


INSTANCE_ID = "psf__requests-5414"
IMAGE_NAME = "gate-id2/psf-requests-5414:base"

DOCKERFILE = (
    PROJECT_ROOT
    / "docker"
    / "requests_5414"
    / "Dockerfile"
)

RAW_CASE_FILE = (
    PROJECT_ROOT
    / "data"
    / "swe_bench_cases"
    / f"{INSTANCE_ID}.json"
)

GENERATED_TEST_FILE = (
    PROJECT_ROOT
    / "case_tests"
    / "requests_5414.py"
)

RUNTIME_DIRECTORY = (
    PROJECT_ROOT
    / ".docker-runtime"
    / INSTANCE_ID
)

GOLD_PATCH_FILE = (
    RUNTIME_DIRECTORY
    / "gold.patch"
)

RESULT_FILE = (
    PROJECT_ROOT
    / "results"
    / "execution"
    / f"{INSTANCE_ID}.json"
)


def load_swe_bench_case() -> dict:
    if not RAW_CASE_FILE.exists():
        raise FileNotFoundError(
            f"找不到 SWE-bench 缺陷记录：{RAW_CASE_FILE}"
        )

    row = json.loads(
        RAW_CASE_FILE.read_text(encoding="utf-8")
    )

    if row.get("instance_id") != INSTANCE_ID:
        raise ValueError(
            "SWE-bench 记录的 instance_id 不正确"
        )

    if row.get("repo") != "psf/requests":
        raise ValueError(
            "当前执行器只能运行 psf/requests"
        )

    if not row.get("base_commit"):
        raise ValueError("缺少 base_commit")

    if not row.get("patch"):
        raise ValueError("缺少修复 patch")

    return row


def prepare_gold_patch(row: dict) -> None:
    RUNTIME_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    GOLD_PATCH_FILE.write_text(
        row["patch"],
        encoding="utf-8",
    )


def classify_result(
    buggy: DockerCommandResult,
    fixed: DockerCommandResult,
) -> str:
    """
    根据 buggy/fixed 两次运行结果判定是否复现。

    pytest 返回码：
    0 = 测试通过
    1 = 测试失败
    2、3、4、5 = 测试执行本身存在问题
    """

    if buggy.timed_out or fixed.timed_out:
        return "TIMEOUT"

    if buggy.returncode == 1:
        if fixed.returncode == 0:
            return "REPRODUCED"

        return "FIX_NOT_VALIDATED"

    if buggy.returncode == 0:
        return "NOT_REPRODUCED"

    return "TEST_ERROR"


def save_result(
    *,
    status: str,
    instance: dict,
    build_result: DockerCommandResult,
    buggy_result: DockerCommandResult | None,
    fixed_result: DockerCommandResult | None,
) -> None:
    RESULT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    result = {
        "instance_id": INSTANCE_ID,
        "repo": instance["repo"],
        "base_commit": instance["base_commit"],
        "status": status,
        "executed_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "build": asdict(build_result),
        "buggy": (
            asdict(buggy_result)
            if buggy_result is not None
            else None
        ),
        "fixed": (
            asdict(fixed_result)
            if fixed_result is not None
            else None
        ),
    }

    RESULT_FILE.write_text(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def print_phase_result(
    result: DockerCommandResult,
) -> None:
    print()
    print(f"===== {result.phase.upper()} =====")
    print(f"returncode: {result.returncode}")

    if result.stdout.strip():
        print(result.stdout.strip())

    if result.stderr.strip():
        print(result.stderr.strip())


def main() -> None:
    ensure_docker_available()

    if not GENERATED_TEST_FILE.exists():
        raise FileNotFoundError(
            f"找不到生成测试：{GENERATED_TEST_FILE}"
        )

    row = load_swe_bench_case()
    prepare_gold_patch(row)

    print(f"Instance: {INSTANCE_ID}")
    print(f"Base commit: {row['base_commit']}")
    print("开始构建缺陷版本镜像……")

    build_result = build_image(
        project_root=PROJECT_ROOT,
        dockerfile=DOCKERFILE,
        image_name=IMAGE_NAME,
        base_commit=row["base_commit"],
    )

    print_phase_result(build_result)

    if build_result.returncode != 0:
        save_result(
            status="SETUP_ERROR",
            instance=row,
            build_result=build_result,
            buggy_result=None,
            fixed_result=None,
        )

        print()
        print("Final status: SETUP_ERROR")
        print(f"Result file: {RESULT_FILE}")
        return

    print()
    print("运行 buggy 容器……")

    buggy_result = run_test_container(
        phase="buggy",
        image_name=IMAGE_NAME,
        test_file=GENERATED_TEST_FILE,
    )

    print_phase_result(buggy_result)

    print()
    print("运行 fixed 容器……")

    fixed_result = run_test_container(
        phase="fixed",
        image_name=IMAGE_NAME,
        test_file=GENERATED_TEST_FILE,
        patch_file=GOLD_PATCH_FILE,
    )

    print_phase_result(fixed_result)

    status = classify_result(
        buggy=buggy_result,
        fixed=fixed_result,
    )

    save_result(
        status=status,
        instance=row,
        build_result=build_result,
        buggy_result=buggy_result,
        fixed_result=fixed_result,
    )

    print()
    print(f"Final status: {status}")
    print(f"Result file: {RESULT_FILE}")


if __name__ == "__main__":
    main()