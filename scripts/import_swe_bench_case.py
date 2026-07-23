import json
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.ipc as ipc


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.schemas import Evidence


INSTANCE_ID = "psf__requests-5414"

ARROW_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "swe-bench_verified-test.arrow"
)

EVIDENCE_FILE = (
    PROJECT_ROOT
    / "data"
    / "evidence_swe_bench.jsonl"
)

RAW_CASE_FILE = (
    PROJECT_ROOT
    / "data"
    / "swe_bench_cases"
    / f"{INSTANCE_ID}.json"
)


def load_instance() -> dict:
    if not ARROW_FILE.exists():
        raise FileNotFoundError(
            f"找不到 Arrow 文件：{ARROW_FILE}"
        )

    with pa.memory_map(str(ARROW_FILE), "r") as source:
        table = ipc.open_stream(source).read_all()

    matches = [
        row
        for row in table.to_pylist()
        if row["instance_id"] == INSTANCE_ID
    ]

    if len(matches) != 1:
        raise ValueError(
            f"应找到 1 条 {INSTANCE_ID}，实际找到 {len(matches)} 条"
        )

    return matches[0]


def convert_to_evidence(row: dict) -> Evidence:
    return Evidence(
        evidence_id="E5414",
        source_type="issue",
        source_text=row["problem_statement"],
        source_location=(
            f"{ARROW_FILE.name}::{row['instance_id']}"
        ),
        target=row["repo"],
        target_version=(
            f"{row['version']}@{row['base_commit']}"
        ),
        precondition=(
            "使用存在该缺陷的 Requests 版本准备 HTTP 请求。"
        ),
        trigger_input=(
            '调用 requests.Request("GET", '
            '"http://.example.com").prepare()。'
        ),
        expected_behavior=(
            "拒绝以点开头的主机名，并抛出 "
            "requests.exceptions.InvalidURL。"
        ),
        observed_behavior=(
            "URL 准备阶段没有正确拒绝该主机名，"
            "发送请求时会泄漏底层 UnicodeError 或 URL 解析异常，"
            "而不是 Requests 的 InvalidURL。"
        ),
    )


def main() -> None:
    row = load_instance()
    evidence = convert_to_evidence(row)

    EVIDENCE_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )
    RAW_CASE_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    # 保存完整 SWE-bench 记录，包括 patch 和 test_patch。
    RAW_CASE_FILE.write_text(
        json.dumps(
            row,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    # 保存项目当前流程能够读取的 Evidence。
    EVIDENCE_FILE.write_text(
        evidence.model_dump_json() + "\n",
        encoding="utf-8",
    )

    print(f"成功导入：{row['instance_id']}")
    print(f"Evidence：{EVIDENCE_FILE}")
    print(f"完整缺陷记录：{RAW_CASE_FILE}")


if __name__ == "__main__":
    main()
