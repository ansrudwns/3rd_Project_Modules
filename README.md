# 모듈 공유 패키지

이 저장소는 실시간 시각 분석, STT, 긴급 알림 판단, Gemini 도구 호출, RAG 메모리 저장/검색 기능을 모듈 단위로 분리한 코드 모음입니다.

## 포함 기능 요약
1. 웹카메라/화면 이미지 분석 + 분석 대기 멘트(Filler) 제공
2. 실시간 음성 인식(STT) 스트림 처리 및 콜백 기반 텍스트 수신
3. `set_timer`, `capture_visual` 도구 스키마(JSON) 정의
4. Gemini 도구 호출 시 실제 동작 핸들러(`set_timer`, `capture_visual`) 제공
5. 긴급 문자/이메일 판별용 시스템 프롬프트 생성
6. 대화 내용을 요약·임베딩해 RAG에 저장하고 이후 대화에서 검색/참조

## 폴더 구조
```text
.
├─ vision_module.py
├─ stt_module.py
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
2. Azure OpenAI / Azure AI Search / Azure Speech 값을 실제 키와 엔드포인트로 채웁니다.

## 모듈 문서
- 전체 개요: `MODULES_OVERVIEW.md`
- 개별 설명:
  - `md/vision_module.md`
  - `md/stt_module.md`
  - `md/urgent_notification_module.md`
  - `md/gemini_tools.md`
  - `md/gemini_tool_handlers.md`
  - `md/memory_manager.md`
  - `md/summarizer.md`
  - `md/embedder.md`
  - `md/search_service.md`
