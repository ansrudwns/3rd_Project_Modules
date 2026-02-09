이 모듈은 대화 종료 시 요약·임베딩·저장을 묶어 처리하고, 현재 맥락에 맞는 과거 메모리를 조회하는 오케스트레이터입니다.

## 핵심 역할
- 자격 증명 확인 후 메모리 기능 활성/비활성 제어
- 대화 로그를 요약하고 임베딩 생성 후 검색 인덱스에 저장
- 현재 맥락 임베딩으로 관련 과거 메모리 검색 및 포맷팅
- 저장 타임스탬프를 한국 시간(`Asia/Seoul`) 기준으로 관리

## 주요 클래스
- `MemoryManager`

## 주요 메서드
- `save_conversation(chat_history)`: 요약 -> 임베딩 -> 저장 파이프라인 실행
- `retrieve_relevant_memories(current_context, top_k)`: 관련 메모리 조회 후 문자열 포맷 반환

## 의존 모듈
- `ConversationSummarizer`
- `TextEmbedder`
- `MemorySearchService`

## 실패 동작
- 초기화/저장/검색 단계 오류는 로그 출력 후 안전하게 스킵 또는 빈 결과 반환
