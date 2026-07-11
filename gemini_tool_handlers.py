import asyncio
import inspect

class GeminiToolHandlers:
    """
    [⚠️ 통합 가이드]
    이 모듈은 Gemini가 도구(Tool)를 호출했을 때 실행되어야 하는 '실제 동작 로직'을 담고 있습니다.
    
    이 코드는 독립적으로 실행되지 않으며, **WebSocket 서버(backend/websocket_server.py)** 내부에서
    클라이언트 상태(clients)와 세션(session)에 접근할 수 있는 환경과 합쳐져야 합니다.
    
    나중에 프로젝트에 합칠 때:
    1. 이 파일의 내용을 `WebSocketServer` 클래스 내부 메서드로 이동시키거나,
    2. 서버에서 이 클래스를 import하여 `handle_tool_call`을 호출하는 방식으로 구현하세요.
    """

    MIN_TIMER_SECONDS = 1
    MAX_TIMER_SECONDS = 86_400

    @staticmethod
    async def handle_set_timer(args: dict, websocket, clients: dict, session):
        """
        [도구 실행]: set_timer
        - 지정된 시간(seconds) 후에 알림을 주는 비동기 태스크를 시작합니다.
        """
        raw_seconds = args.get("seconds", 10)
        if isinstance(raw_seconds, bool):
            raise ValueError("seconds must be an integer")
        try:
            seconds = int(raw_seconds)
        except (TypeError, ValueError) as exc:
            raise ValueError("seconds must be an integer") from exc
        if not GeminiToolHandlers.MIN_TIMER_SECONDS <= seconds <= GeminiToolHandlers.MAX_TIMER_SECONDS:
            raise ValueError(
                f"seconds must be between {GeminiToolHandlers.MIN_TIMER_SECONDS} "
                f"and {GeminiToolHandlers.MAX_TIMER_SECONDS}"
            )

        state = clients.get(websocket)
        if not state or state.get("should_stop"):
            return {
                "result": "Timer was not started because the client is disconnected.",
                "status": "CLIENT_UNAVAILABLE",
            }
        input_queue = state.get("input_queue")
        if input_queue is None or not hasattr(input_queue, "put"):
            return {
                "result": "Timer was not started because the input queue is unavailable.",
                "status": "CLIENT_UNAVAILABLE",
            }
        print(f"[Tool] 타이머 설정: {seconds}초")
        
        # 1. 비동기 콜백 함수 정의
        async def voice_timer_callback(ws, sec):
            await asyncio.sleep(sec)
            # 웹소켓 연결이 여전히 유효한지 확인
            current_state = clients.get(ws)
            if current_state and not current_state.get("should_stop"):
                # AI에게 '시간이 됐다'고 알리는 시스템 프롬프트 주입
                await current_state['input_queue'].put(
                    f"[SYSTEM EVENT: TIMER EXPIRED] The timer for {sec} seconds has finished. You MUST speak now. Say: '약속한 시간이 되었어!' and resume the conversation."
                )

        # 2. 백그라운드 태스크로 실행
        asyncio.create_task(voice_timer_callback(websocket, seconds))
        
        return {
            "result": "Timer started. Waiting for system signal.",
            "status": "SILENCE_REQUIRED",
            "instruction": "Do NOT speak until you receive the time-up signal."
        }

    @staticmethod
    async def handle_capture_visual(websocket, clients: dict, emit_capture_request_func):
        """
        [도구 실행]: capture_visual
        - 프론트엔드에 '현재 화면(카메라/공유화면)을 캡처해서 보내라'는 요청을 보냅니다.
        
        Args:
            emit_capture_request_func: 서버에 정의된 `_emit_capture_request` 함수 (콜백)
        """
        print("[Tool] 시각 캡처 요청 (capture_visual)")
        
        if websocket in clients:
            if clients[websocket].get('visual_on', False):
                # 실제 캡처 요청 전송 (Backend -> Frontend)
                # 이 함수는 websocket_server.py에 정의된 것을 전달받아야 함
                emitted = emit_capture_request_func(
                    websocket, "LLM Tool Trigger", reason="llm_tool"
                )
                if inspect.isawaitable(emitted):
                    await emitted
                
                return "Snapshot requested. Wait for image analysis result."
            else:
                return "Error: Visual input is disabled. Ask the user to enable camera or screen share."
        return "Error: Client disconnected."
