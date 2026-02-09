class GeminiToolDefinitions:
    """
    Gemini Live API에서 사용할 Function Calling 도구(Tool) 정의 모음.
    프론트엔드/백엔드 간의 약속인 '도구 이름'과 '파라미터' 규격을 통일합니다.
    """

    @staticmethod
    def get_all_tools() -> list[dict]:
        """
        Gemini 연결 설정(ToolsConfig)에 들어갈 도구 리스트를 반환합니다.
        """
        return [
            GeminiToolDefinitions.SET_TIMER,
            GeminiToolDefinitions.CAPTURE_VISUAL
        ]

    # 1. 타이머 도구
    SET_TIMER = {
        "name": "set_timer",
        "description": "Sets a timer to call the user back later. This function returns immediately, but the timer runs in the background. Do not assume time has passed until you receive a specific system prompt.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "seconds": {
                    "type": "INTEGER", 
                    "description": "The number of seconds to wait before calling back."
                }
            },
            "required": ["seconds"]
        }
    }

    # 2. 시각 캡처 도구 (카메라/화면 공유)
    CAPTURE_VISUAL = {
        "name": "capture_visual",
        "description": "Captures the user's current view (camera or screen share) to analyze visual information. The image is a static snapshot. CALL THIS AGAIN whenever the user asks about changes, updates, or 'now'. Use this whenever the user asks about something visible, tells you to look, asks 'what is this?', or asks about the shared screen content. Only works if the user has visual input enabled.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": []
        }
    }
