이 모듈은 Azure AI Search 인덱스를 생성/복구하고, 메모리 문서를 업로드·벡터 검색하는 저장소 계층입니다.

## 핵심 역할
- 인덱스 존재 여부 확인 및 누락 시 자동 생성
- 대화 메모리 문서 업로드(태그/사실 필드 직렬화 포함)
- 임베딩 기반 유사도 검색 및 결과 역직렬화
- 런타임 인덱스 삭제 상황에서 복구 후 재시도
- 업로드 시 원본 메모리 객체를 변경하지 않고 요약·사실·태그를 로그에 출력하지 않음
- 검색 개수 `top_k`를 1~50으로 제한

## 주요 클래스
- `MemorySearchService`

## 주요 메서드
- `upload_memory(memory)`: 메모리 문서 저장
- `search_memories(query_embedding, top_k, filter_mood)`: 벡터 검색 실행

## 데이터 계약 포인트
- 저장 시 `tags/facts`는 문자열로 직렬화되어 인덱스에 저장됩니다.
- 조회 시 `tags/facts`는 리스트로 복원되어 상위 로직으로 반환됩니다.
- `filter_mood`는 OData 문자열 escape 후 필터에 반영됩니다.

## 외부 의존성
- `azure-search-documents`
- 환경 변수: `AZURE_SEARCH_ENDPOINT`, `AZURE_SEARCH_KEY`, `AZURE_SEARCH_INDEX_NAME`
