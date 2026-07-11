이 모듈은 Gemini가 `set_timer`/`capture_visual` 도구를 호출했을 때 실제 동작을 수행하는 실행 핸들러입니다.

## 핵심 역할
- Gemini Function Calling 결과를 서버 동작으로 연결합니다.
- `set_timer` 호출 시 비동기 타이머 태스크를 생성하고 만료 이벤트를 입력 큐로 전달합니다.
- `capture_visual` 호출 시 프론트엔드에 스냅샷 캡처 요청을 전달합니다.

## 주요 클래스
- `GeminiToolHandlers`

## 주요 메서드
- `handle_set_timer(args, websocket, clients, session)`
- `handle_capture_visual(websocket, clients, emit_capture_request_func)`

## 통합 방식
- 이 파일은 단독 실행 모듈이 아니라 서버 통합용 모듈입니다.
- 최종 통합 시 `WebSocketServer` 내부 메서드로 이동하거나, 서버에서 import 후 tool dispatch에서 호출해야 합니다.
- 의존 상태 키 예시: `clients[ws]['should_stop']`, `clients[ws]['input_queue']`, `clients[ws]['visual_on']`

## 주의사항
- `emit_capture_request_func`가 async 함수라면 호출부를 `await`로 맞춰야 합니다.
- 연결 종료/비활성 상태 처리 로직은 메인 서버 정책과 동일하게 유지해야 합니다.
- 타이머는 1초 이상 86,400초 이하의 정수만 허용하며, 연결 상태와 입력 큐를
  확인한 뒤에만 백그라운드 태스크를 생성합니다.
