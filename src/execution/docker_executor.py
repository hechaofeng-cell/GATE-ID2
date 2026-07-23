from __future__ import annotations

import shutil
import subprocess
import uuid
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DockerCommandResult:
    """一次 Docker 命令的执行结果。"""

    phase: str
    command: tuple[str, ...]
    returncode: int
    stdout: str
    stderr: str
    timed_out: bool = False


def ensure_docker_available() -> None:
    """检查本机是否安装并启动 Docker。"""

    if shutil.which("docker") is None:
        raise RuntimeError(
            "找不到 docker 命令，请先安装并启动 Docker。"
        )

    result = subprocess.run(
        ["docker", "info"],
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode != 0:
        raise RuntimeError(
            "无法连接 Docker 服务：\n"
            + result.stderr.strip()
        )


def build_image(
    *,
    project_root: Path,
    dockerfile: Path,
    image_name: str,
    base_commit: str,
    timeout_seconds: int = 600,
) -> DockerCommandResult:
    """构建包含缺陷版本源码的 Docker 镜像。"""

    command = (
        "docker",
        "build",
        "--file",
        str(dockerfile),
        "--tag",
        image_name,
        "--build-arg",
        f"BASE_COMMIT={base_commit}",
        str(project_root),
    )

    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired as exc:
        return DockerCommandResult(
            phase="build",
            command=command,
            returncode=124,
            stdout=_timeout_text(exc.stdout),
            stderr=_timeout_text(exc.stderr),
            timed_out=True,
        )

    return DockerCommandResult(
        phase="build",
        command=command,
        returncode=completed.returncode,
        stdout=completed.stdout,
        stderr=completed.stderr,
    )


def run_test_container(
    *,
    phase: str,
    image_name: str,
    test_file: Path,
    patch_file: Path | None = None,
    timeout_seconds: int = 120,
) -> DockerCommandResult:
    """
    在临时容器中运行生成的 pytest。

    patch_file=None:
        运行缺陷版本。

    patch_file 不为空:
        先应用修复补丁，再运行同一份测试。
    """

    container_name = (
        f"gate-id2-requests-5414-{phase}-"
        f"{uuid.uuid4().hex[:8]}"
    )

    shell_steps: list[str] = []

    if patch_file is not None:
        shell_steps.extend(
            [
                "git apply --check /gate/gold.patch",
                "git apply /gate/gold.patch",
            ]
        )

    shell_steps.append(
        "python -m pytest /gate/generated_test.py -q"
    )

    shell_command = " && ".join(shell_steps)

    command_parts = [
        "docker",
        "run",
        "--name",
        container_name,
        "--rm",
        "--network",
        "none",
        "--cpus",
        "1",
        "--memory",
        "1g",
        "--pids-limit",
        "256",
        "--security-opt",
        "no-new-privileges",
        "--cap-drop",
        "ALL",
        "--mount",
        (
            "type=bind,"
            f"source={test_file.resolve()},"
            "target=/gate/generated_test.py,"
            "readonly"
        ),
    ]

    if patch_file is not None:
        command_parts.extend(
            [
                "--mount",
                (
                    "type=bind,"
                    f"source={patch_file.resolve()},"
                    "target=/gate/gold.patch,"
                    "readonly"
                ),
            ]
        )

    command_parts.extend(
        [
            image_name,
            "/bin/sh",
            "-lc",
            shell_command,
        ]
    )

    command = tuple(command_parts)

    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired as exc:
        subprocess.run(
            [
                "docker",
                "rm",
                "--force",
                container_name,
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )

        return DockerCommandResult(
            phase=phase,
            command=command,
            returncode=124,
            stdout=_timeout_text(exc.stdout),
            stderr=_timeout_text(exc.stderr),
            timed_out=True,
        )

    return DockerCommandResult(
        phase=phase,
        command=command,
        returncode=completed.returncode,
        stdout=completed.stdout,
        stderr=completed.stderr,
    )


def _timeout_text(value: str | bytes | None) -> str:
    if value is None:
        return ""

    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")

    return value