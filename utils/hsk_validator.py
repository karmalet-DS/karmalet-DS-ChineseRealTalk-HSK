"""
HSK 어휘 검증 모듈
─────────────────
LLM이 생성한 중국어 텍스트의 어휘가 지정된 HSK 등급 범위 내에 있는지
사후 검증(post-validation)한다.

어휘 데이터 출처:
  - drkameleon/complete-hsk-vocabulary (HSK 1-6 + 신HSK 3.0)
  - ivankra/hsk30 (HSK 3.0 공식 어휘표)
"""

import json
import os
import re
from dataclasses import dataclass
from typing import Optional

import jieba

# ─────────────────────────────────────────────
# 어휘 사전 로드
# ─────────────────────────────────────────────
_VOCAB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "hsk_vocab.json")
_WORD_TO_LEVEL: dict[str, int] = {}
_LEVEL_TO_WORDS: dict[int, set[str]] = {i: set() for i in range(1, 7)}


def _load_vocab():
    global _WORD_TO_LEVEL, _LEVEL_TO_WORDS
    if _WORD_TO_LEVEL:
        return
    with open(_VOCAB_PATH, encoding="utf-8") as f:
        by_level = json.load(f)
    for lv_str, words in by_level.items():
        lv = int(lv_str)
        for w in words:
            _WORD_TO_LEVEL[w] = lv
            _LEVEL_TO_WORDS[lv].add(w)
    # jieba에 HSK 어휘 등록 (분절 정확도 향상)
    for w in _WORD_TO_LEVEL:
        jieba.suggest_freq(w, True)


# ─────────────────────────────────────────────
# 중국어 텍스트에서 어휘 추출
# ─────────────────────────────────────────────
_RE_CHINESE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]+")


def extract_chinese_tokens(text: str) -> list[str]:
    """텍스트에서 중국어 부분만 추출 후 jieba 분절."""
    chinese_parts = _RE_CHINESE.findall(text)
    tokens: list[str] = []
    for part in chinese_parts:
        tokens.extend(jieba.lcut(part))
    # 단일 문자 중복 제거, 1자 이상만
    return list(dict.fromkeys(t for t in tokens if len(t) >= 1))


# ─────────────────────────────────────────────
# 검증 결과 데이터 클래스
# ─────────────────────────────────────────────
@dataclass
class WordInfo:
    word: str
    hsk_level: Optional[int]  # None이면 HSK 범위 밖


@dataclass
class ValidationResult:
    target_level: int
    total_tokens: int
    within_level: list[WordInfo]     # 목표 등급 이하
    above_level: list[WordInfo]      # 목표 등급 초과
    unknown: list[WordInfo]          # HSK 어휘표에 없음
    compliance_rate: float           # 적합률 (0~1)


# ─────────────────────────────────────────────
# 핵심 검증 함수
# ─────────────────────────────────────────────
def validate_hsk_level(text: str, target_level: int) -> ValidationResult:
    """
    텍스트의 중국어 어휘를 분절하여 각 토큰의 HSK 등급을 판정하고,
    목표 등급 대비 적합률을 반환한다.
    """
    _load_vocab()
    tokens = extract_chinese_tokens(text)

    within = []
    above = []
    unknown = []

    for t in tokens:
        lv = _WORD_TO_LEVEL.get(t)
        if lv is None:
            # 단일 글자인 경우 — 흔한 허사/조사는 무시
            if len(t) == 1 and t in "的了是在不有我他她它这那个们和也都很就要会能让把被给对说看去来到得过还":
                within.append(WordInfo(t, 1))
                continue
            unknown.append(WordInfo(t, None))
        elif lv <= target_level:
            within.append(WordInfo(t, lv))
        else:
            above.append(WordInfo(t, lv))

    total = len(within) + len(above) + len(unknown)
    # 적합률: within / (within + above), unknown은 별도 처리
    known_total = len(within) + len(above)
    rate = len(within) / known_total if known_total > 0 else 1.0

    return ValidationResult(
        target_level=target_level,
        total_tokens=total,
        within_level=within,
        above_level=above,
        unknown=unknown,
        compliance_rate=rate,
    )


def format_validation_report(result: ValidationResult) -> str:
    """검증 결과를 사람이 읽기 좋은 한국어 마크다운으로 포맷."""
    lines = []
    pct = result.compliance_rate * 100

    if pct >= 90:
        emoji = "✅"
        verdict = "적합"
    elif pct >= 70:
        emoji = "⚠️"
        verdict = "일부 초과"
    else:
        emoji = "❌"
        verdict = "부적합"

    lines.append(f"### {emoji} HSK {result.target_level}급 어휘 검증 — {verdict} ({pct:.0f}%)")
    lines.append("")
    lines.append(f"- **전체 토큰**: {result.total_tokens}개")
    lines.append(f"- **등급 이내**: {len(result.within_level)}개")
    lines.append(f"- **등급 초과**: {len(result.above_level)}개")
    lines.append(f"- **HSK 외**: {len(result.unknown)}개")

    if result.above_level:
        lines.append("")
        lines.append("**⬆️ 목표 등급 초과 어휘:**")
        for wi in sorted(result.above_level, key=lambda x: (x.hsk_level or 99)):
            lines.append(f"- **{wi.word}** → HSK {wi.hsk_level}급")

    if result.unknown:
        lines.append("")
        lines.append("**❓ HSK 어휘표 미등재:**")
        unknowns = [wi.word for wi in result.unknown]
        lines.append(f"- {', '.join(unknowns)}")

    return "\n".join(lines)


def get_level_vocab_hint(target_level: int, max_words: int = 50) -> str:
    """프롬프트에 삽입할 해당 등급 핵심 어휘 힌트 생성."""
    _load_vocab()
    words = set()
    for lv in range(1, target_level + 1):
        words |= _LEVEL_TO_WORDS.get(lv, set())
    sample = sorted(words)[:max_words]
    return ", ".join(sample)
