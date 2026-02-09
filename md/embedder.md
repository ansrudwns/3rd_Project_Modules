이 모듈은 텍스트를 Azure OpenAI 임베딩 벡터로 변환해 RAG 검색 입력을 생성합니다.

## 핵심 역할
- 요약문/쿼리 문장을 벡터화해 벡터 검색 파이프라인에 전달합니다.
- 입력이 비어 있거나 임베딩 생성이 실패하면 예외를 발생시켜 상위에서 처리하게 합니다.

## 주요 클래스
- `TextEmbedder`

## 주요 메서드
- `embed(text)`: 텍스트 -> 임베딩 벡터(`list[float]`)

## 외부 의존성
- `openai.AzureOpenAI`
- 환경 변수: `AZURE_OPENAI_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_EMBEDDING_DEPLOYMENT`

## 실패 처리
- `ValueError`: 빈 입력
- `RuntimeError`: 임베딩 생성 실패
