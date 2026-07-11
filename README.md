# 모듈 공유 패키지

> **프로젝트 종료 후 감사·개선:** 당시 코드는 `main`에 보존하고, 이후의
> 테스트·안전성 보완은 별도 Draft PR에서 비교할 수 있도록 관리합니다.

이 저장소는 Aira 개발 과정에서 실시간 시각 분석, STT, 긴급 알림 프롬프트,
Gemini 도구 호출, Azure AI Search 기반 벡터 메모리를 각각 실험하기 위해
분리한 **독립 모듈 PoC 모음**입니다. 완성된 Aira 애플리케이션이나 단독 실행
서버가 아니며, 실제 서비스에 사용하려면 세션·WebSocket·권한 관리 계층과의
별도 통합이 필요합니다.

## 구현 범위

| 모듈 | 이 저장소에서 확인 가능한 범위 | 별도 통합이 필요한 부분 |
| --- | --- | --- |
| STT | Azure Speech Push Stream 래퍼와 콜백 | 실제 오디오 입력·세션 수명주기 |
| Gemini 도구 | `set_timer`, `capture_visual` 스키마와 핸들러 | Gemini 세션의 tool dispatch |
| 벡터 메모리 | 요약→임베딩→Azure AI Search 저장·검색 파이프라인 | 사용자 격리·대화 서버 연결 |
| Vision | Base64 이미지 분석과 결과 파싱 | 카메라·화면 캡처 전달 |
| 긴급 알림 | 외부 메시지를 분리한 분류 프롬프트 생성 | 실제 문자·이메일 수신과 최종 정책 |

이 저장소에는 **intent router가 없습니다.** Intent routing과 실시간 외부 API
오케스트레이션은 Aira 백엔드 저장소에서 확인해야 합니다.

## 포함 기능 요약
1. 웹카메라/화면 이미지 분석 + 분석 대기 멘트(Filler) 제공
2. 실시간 음성 인식(STT) 스트림 처리 및 콜백 기반 텍스트 수신
3. `set_timer`, `capture_visual` 도구 스키마(JSON) 정의
4. Gemini 도구 호출 시 실제 동작 핸들러(`set_timer`, `capture_visual`) 제공
5. 긴급 문자/이메일 분류용 시스템 프롬프트 생성
6. 대화 내용을 요약·임베딩해 Azure AI Search에 저장하고 벡터 검색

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

## 키 없이 검증

```bash
python -m unittest discover -s tests -v
python -m compileall -q .
```

회귀 테스트는 요약 실패 처리, 비신뢰 프롬프트 데이터 분리, 타이머 입력 범위,
비동기 캡처 콜백, 메모리 로그·입력 불변성을 검증합니다. 실제 Azure Speech,
Azure OpenAI, Azure AI Search 호출은 유효한 서비스 키가 있을 때 별도로 검증해야 합니다.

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
