이 모듈은 카메라/스크린샷 이미지를 Azure OpenAI 비전 모델로 분석해 구조화된 설명으로 반환합니다.

## 핵심 역할
- 이미지(Base64)를 입력받아 `SUBJECT/EXPRESSION/COLOR/ACTION/TEXT/DESCRIPTION/CONFIDENCE` 형식으로 분석합니다.
- 분석 결과를 `raw`, `kv`, `normalized` 형태로 정리해 상위 로직이 바로 쓰기 쉽게 제공합니다.
- 분석 대기 중 사용자 경험을 위해 filler 멘트를 쿨다운 기반으로 제공합니다.

## 주요 클래스
- `VisionAnalyzer`

## 주요 메서드
- `get_filler_phrase()`: 중복/쿨다운을 고려한 자연스러운 대기 멘트 반환
- `analyze_image(image_base64)`: 비전 분석 실행(비동기) 후 구조화 결과 반환

## 외부 의존성
- `openai.AzureOpenAI`
- 환경 변수: `AZURE_OPENAI_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_VISION_DEPLOYMENT`

## 반환 데이터 요약
- 성공: `{"raw": str, "normalized": str, "kv": dict}`
- 실패: `{"error": str}`
