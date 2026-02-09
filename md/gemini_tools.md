이 모듈은 Gemini Live Function Calling에서 사용할 도구 스키마를 한 곳에서 정의하고 공유합니다.

## 핵심 역할
- 프론트엔드/백엔드가 동일한 도구 이름과 파라미터 규격을 사용하도록 단일 소스 역할을 합니다.
- 세션 설정 시 바로 주입 가능한 도구 리스트를 제공합니다.

## 주요 클래스
- `GeminiToolDefinitions`

## 주요 도구 정의
- `set_timer`: 초 단위 타이머 예약
- `capture_visual`: 현재 시각 입력(카메라/화면 공유) 스냅샷 요청

## 주요 메서드
- `get_all_tools()`: 전체 도구 스키마 리스트 반환

## 출력 형식
- `list[dict]` (Gemini 도구 선언 스키마 목록)
