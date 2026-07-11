# Aira 독립 모듈 PoC 개요

이 저장소는 실시간 시각 분석, STT, 긴급 알림 프롬프트, Gemini 도구 호출,
벡터 메모리 저장·검색을 각각 분리해 검증한 코드 모음입니다. 모듈 사이의
완성된 애플리케이션 통합이나 intent routing은 이 저장소의 범위가 아닙니다.

## 상위(Top-level) 모듈
- [Vision 모듈](./md/vision_module.md)
- [STT 모듈](./md/stt_module.md)
- [긴급 알림 모듈](./md/urgent_notification_module.md)
- [Gemini 도구 모듈](./md/gemini_tools.md)
- [Gemini 도구 핸들러 모듈](./md/gemini_tool_handlers.md)

## RAG 모듈
- [메모리 매니저](./md/memory_manager.md)
- [임베더](./md/embedder.md)
- [검색 서비스](./md/search_service.md)
- [요약기](./md/summarizer.md)
