이 모듈은 대화 로그를 LLM으로 요약해 `tags/mood/summary/facts` 구조의 메모리 저장용 데이터로 변환합니다.

## 핵심 역할
- 대화 전문을 입력받아 JSON 중심의 구조화 요약 생성
- 모델 출력이 흔들릴 때를 대비해 레거시 마크다운 파서 fallback 제공
- 태그/사실 배열 정규화 및 기본값 보정
- 대화 원문을 비신뢰 사용자 데이터로 분리해 시스템 지시와 섞이지 않도록 전달

## 주요 클래스
- `ConversationSummarizer`

## 주요 메서드
- `summarize(chat_history)`: 구조화 요약 딕셔너리 반환

## 출력 스키마
- `tags: list[str]`
- `mood: str`
- `summary: str`
- `facts: list[str]`
- `raw_text: str`

## 외부 의존성
- `openai.AzureOpenAI`
- 환경 변수: `AZURE_OPENAI_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_GPT_DEPLOYMENT`

## 실패 동작
- 공급자 오류나 허용 길이 초과 시 `summary`를 빈 문자열로 반환합니다.
- 실패 문구를 정상 요약처럼 저장하지 않도록 상위 `MemoryManager`가 저장을 중단합니다.
