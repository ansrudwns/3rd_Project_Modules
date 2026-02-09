# 모듈 공유 패키지

이 프로젝트는 실시간 시각 분석, 긴급 알림 판단, Gemini 도구 정의/핸들링, 그리고 RAG 기반 대화 메모리(저장/참조) 기능을 모듈 형태로 분리한 코드입니다.

## 포함 기능 요약
1. 웹카메라/화면 이미지 분석 + 분석 대기 멘트(Filler) 제공
2. `set_timer`, `capture_visual` 도구 스키마(JSON) 정의
3. Gemini 도구 호출 시 실행되는 핸들러 로직(`set_timer`, `capture_visual`) 제공
4. 긴급 문자/이메일 판별용 시스템 프롬프트 생성
5. 대화 내용을 요약·임베딩해 RAG에 저장하고 이후 대화에서 검색/참조

## 폴더 구조
```text
.
├─ vision_module.py
├─ urgent_notification_module.py
├─ gemini_tools.py
├─ gemini_tool_handlers.py
├─ rag_module/
│  ├─ memory_manager.py
│  ├─ summarizer.py
│  ├─ embedder.py
│  └─ search_service.py
├─ md/                     # 모듈 설명 문서
└─ env/
   ├─ requirements.txt
   └─ .env.example
```

## 설치 방법
```bash
pip install -r env/requirements.txt
```

## 환경변수 설정
1. `env/.env.example` 내용을 복사해 `.env` 파일을 만듭니다.
2. Azure OpenAI / Azure AI Search 값들을 실제 키와 엔드포인트로 채웁니다.

## 모듈 문서
- 전체 개요: `MODULES_OVERVIEW.md`
- 개별 설명: `md/vision_module.md`, `md/urgent_notification_module.md`, `md/gemini_tools.md`, `md/gemini_tool_handlers.md`, `md/memory_manager.md`, `md/summarizer.md`, `md/embedder.md`, `md/search_service.md`
