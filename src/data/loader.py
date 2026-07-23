import json
from pathlib import Path

from pydantic import ValidationError

from src.schemas import Evidence


class EvidenceLoadError(Exception):
    """证据文件读取或校验失败。"""


def load_evidence_file(file_path: str | Path) -> list[Evidence]:
    """
    从 JSONL 文件中读取并校验所有证据。

    每一行必须是一个 JSON 对象，并且必须符合 Evidence Schema。

    Args:
        file_path:
            JSONL 文件路径。

    Returns:
        通过校验的 Evidence 对象列表。

    Raises:
        FileNotFoundError:
            文件不存在。

        EvidenceLoadError:
            JSON 格式错误、Schema 校验失败或 evidence_id 重复。
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"证据文件不存在：{path}")

    if not path.is_file():
        raise EvidenceLoadError(f"证据路径不是文件：{path}")

    evidence_list: list[Evidence] = []
    evidence_ids: set[str] = set()

    with path.open(
        mode="r",
        encoding="utf-8",
    ) as file:
        for line_number, raw_line in enumerate(file, start=1):
            line = raw_line.strip()

            # 允许文件中存在空行。
            if not line:
                continue

            try:
                raw_data = json.loads(line)
            except json.JSONDecodeError as exc:
                raise EvidenceLoadError(
                    f"第 {line_number} 行不是合法 JSON：{exc.msg}"
                ) from exc

            if not isinstance(raw_data, dict):
                raise EvidenceLoadError(
                    f"第 {line_number} 行必须是 JSON 对象，"
                    f"实际类型为 {type(raw_data).__name__}"
                )

            try:
                evidence = Evidence.model_validate(raw_data)
            except ValidationError as exc:
                raise EvidenceLoadError(
                    f"第 {line_number} 行不符合 Evidence Schema：\n{exc}"
                ) from exc

            if evidence.evidence_id in evidence_ids:
                raise EvidenceLoadError(
                    f"第 {line_number} 行存在重复 evidence_id："
                    f"{evidence.evidence_id}"
                )

            evidence_ids.add(evidence.evidence_id)
            evidence_list.append(evidence)

    if not evidence_list:
        raise EvidenceLoadError(
            f"证据文件中没有有效数据：{path}"
        )

    return evidence_list


def load_one_evidence(
    file_path: str | Path,
    evidence_id: str,
) -> Evidence:
    """
    根据 evidence_id 读取指定证据。

    Args:
        file_path:
            JSONL 文件路径。

        evidence_id:
            需要查找的证据编号，例如 E001。

    Returns:
        对应的 Evidence 对象。

    Raises:
        EvidenceLoadError:
            没有找到指定 evidence_id。
    """

    evidence_list = load_evidence_file(file_path)

    for evidence in evidence_list:
        if evidence.evidence_id == evidence_id:
            return evidence

    raise EvidenceLoadError(
        f"没有找到 evidence_id={evidence_id} 的证据"
    )