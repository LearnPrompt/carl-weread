from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ReadingInput:
    book_title: str
    chapter_title: str
    highlights: list[str] = field(default_factory=list)
    current_problem: str = ""
    transcript: str = ""


def _first_highlight(reading: ReadingInput) -> str:
    if reading.highlights:
        return reading.highlights[0].strip()
    if reading.transcript.strip():
        return _first_sentence(reading.transcript)
    return "这次阅读需要补一条具体划线或读后想法。"


def _first_sentence(text: str) -> str:
    normalized = " ".join(text.split())
    for marker in ("。", "！", "？", ".", "!", "?"):
        if marker in normalized:
            return normalized.split(marker, 1)[0].strip() + marker
    return normalized[:120].strip()


def _concept_name(reading: ReadingInput) -> str:
    text = " ".join([_first_highlight(reading), reading.current_problem, reading.transcript])
    if "仪式" in text or "宗祠" in text or "公共" in text:
        return "公共建筑的仪式性"
    if "前史" in text or "源头" in text or "古典" in text:
        return "源头也有前史"
    if "验证" in text:
        return "阅读进入验证链路"
    if "行动" in reading.current_problem:
        return "行动型阅读"
    return "上下文驱动阅读"


def _problem(reading: ReadingInput) -> str:
    if reading.current_problem:
        return reading.current_problem
    if reading.transcript.strip():
        return "这次阅读先不要求用户填表，而是从口述里提炼一个真实认知更新。"
    return "这次阅读还没有绑定到具体问题，需要补充它解释了哪个真实卡点。"


def _apply_action(reading: ReadingInput) -> str:
    text = " ".join([reading.transcript, *reading.highlights, reading.current_problem])
    if "宗祠" in text or "仪式" in text or "神庙" in text:
        return "找一个熟悉的公共建筑，用一句话验证它是否也是“集体仪式和共同身份的容器”。"
    if reading.transcript.strip():
        return "保留原始口述，再把其中一个认知更新改写成今天能验证的一句话。"
    return "把这次阅读里的一个判断，改写成当前项目里可检查的验证标准，并在今天推进一次。"


def build_action_card(reading: ReadingInput) -> str:
    """Build an Obsidian-ready action card from a reading note."""
    highlight = _first_highlight(reading)
    concept = _concept_name(reading)
    problem = _problem(reading)
    apply_action = _apply_action(reading)
    transcript_block = (
        f"\n## 原始口述\n{reading.transcript.strip()}\n"
        if reading.transcript.strip()
        else ""
    )

    return f"""# 阅读行动卡｜《{reading.book_title}》{reading.chapter_title}
{transcript_block}

## 一句话收获
{highlight}

## 它解释了我最近哪个问题
{problem}

## 可以马上改的一个动作
{apply_action}

## 可沉淀的原子笔记
[[{concept}]]：阅读不是先让用户填结构，而是保留自然表达，再把其中能改变判断或行动的部分沉淀下来。只有能改变下一步动作的内容，才真正进入了工作系统。

## 可发展的内容选题
标题方向：AI 时代读书，不该从书单开始，而该从你今天卡住的问题开始。
切入角度：用《{reading.book_title}》这一节作为例子，展示如何把一段阅读变成一个项目动作。
""".strip()
