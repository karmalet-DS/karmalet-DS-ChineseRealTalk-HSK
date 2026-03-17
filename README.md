# 🀄 ChineseRealTalk (HSK 어휘 검증 탑재)

> **소셜미디어 중국어 텍스트를 LLM으로 교육 자료로 변환하는 인터랙티브 플랫폼**

논문 연계 프로젝트:  
**"살아있는 중국어 교재를 만드는 LLM — 소셜미디어 텍스트의 교육적 변환과 활용"**  
박민준 (덕성여자대학교) | *AI와 중국어 교육* (2026)

---

## v1.1 — HSK 어휘 사후 검증 (Post-Validation)

기존 버전에서는 LLM에 HSK 등급을 프롬프트로 지시할 뿐, 생성 결과의 어휘 수준을 객관적으로 검증하지 못했습니다.  
v1.1은 **공개 HSK 어휘 데이터베이스 11,498개**를 탑재하여, LLM 생성 결과를 사후 검증합니다.

### 검증 파이프라인

```
교사가 HSK 등급 설정 (슬라이더)
        ↓
프롬프트에 등급 + 어휘 힌트 삽입 → LLM 생성
        ↓
jieba 분절 → 토큰별 HSK 등급 대조
        ↓
적합률 리포트 (등급 초과·미등재 어휘 표시)
```

### 어휘 데이터 출처

| 출처 | 설명 |
|------|------|
| [drkameleon/complete-hsk-vocabulary](https://github.com/drkameleon/complete-hsk-vocabulary) | HSK 1–6급 (구) + 신HSK 3.0 (1–9급) 통합 어휘 |
| [ivankra/hsk30](https://github.com/ivankra/hsk30) | HSK 3.0 공식 어휘표 (2023년판) |

신HSK 3.0 (9단계)은 기존 HSK 6단계로 매핑:  
`1→1, 2→2, 3→3, 4→4, 5→5, 6→5, 7→6, 8→6, 9→6`

---

## 주요 기능

### 📝 수준별 텍스트 변환기
- 微博·小红书·微信 등 소셜미디어 원문을 HSK 수준별로 자동 변환
- 변경된 표현과 이유를 목록으로 제공
- **🔬 변환 결과 HSK 어휘 검증** — 적합률 자동 표시
- 결과 다운로드 (.txt)

### 🔍 신조어·어려운 표현 자동 주석기
- 신조어·속어·관용어·문화어 자동 감지 및 카드형 주석 생성
- 병음, 의미, 예문, HSK 등급 표시
- 단어장 내보내기 (.csv) → Anki 플래시카드 활용 가능

### 📋 이해도 점검 문항 생성기
- 이해 확인 문항 (객관식·단답형·O/X·서술형)
- 토론 질문 및 핵심 어휘 목록 자동 생성
- **🔬 문항 내 중국어 HSK 어휘 검증**
- 수업 자료 다운로드 (.txt)

---

## 실행 방법

### 1. 패키지 설치

```bash
pip install -r requirements.txt
```

### 2. 앱 실행

```bash
streamlit run app.py
```

### 3. API Key 입력

앱 실행 후 사이드바에서 OpenAI 또는 Anthropic API Key를 입력하세요.

---

## 지원 모델

| 제공자 | 모델 |
|--------|------|
| OpenAI | gpt-4o, gpt-4o-mini, gpt-4-turbo |
| Anthropic | claude-opus-4-5, claude-sonnet-4-5, claude-haiku-4-5 |

---

## 프로젝트 구조

```
ChineseRealTalk/
├── app.py                  # 메인 Streamlit 앱
├── requirements.txt
├── .env.example            # API Key 설정 예시
├── data/
│   └── hsk_vocab.json      # HSK 1-6급 통합 어휘 (11,498개)
├── utils/
│   ├── llm.py              # OpenAI / Claude 공통 호출 인터페이스
│   ├── prompts.py          # 기능별 프롬프트 템플릿 (어휘 힌트 포함)
│   └── hsk_validator.py    # HSK 어휘 검증 모듈 (jieba 분절 + 등급 대조)
├── experiment/
│   └── run_experiment.py   # 논문 실험 스크립트
└── slang_data/             # 신조어·속어 데이터셋
```

---

## 관련 연구

- 박민준 (2025). *From Plain to Hierarchical: Knowledge-Augmented Prompting for Chinese Factivity Inference*. CCL25-Eval.
- 박정구·유수경·박민준·강병규 (2024). *XAI 기반의 중국어 문두 다중논항 어순 해석 모델 연구*. 中國言語硏究.
- 박민준 (2026). *中韓網絡仇恨言論比較*. Chinese Language and Discourse, 17(1).
