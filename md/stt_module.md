이 모듈은 Azure Speech SDK를 사용해 음성 스트림(PCM)을 실시간 텍스트로 변환하는 STT 엔진입니다.

## 핵심 역할
- PushAudioInputStream 기반으로 오디오 바이트를 받아 연속 음성 인식을 수행합니다.
- 중간 인식(`on_recognizing`)과 최종 인식(`on_recognized`) 콜백을 분리해 제공합니다.
- 서버에서 마이크/웹소켓 오디오 입력을 STT 결과 텍스트로 변환하는 계층으로 사용됩니다.

## 주요 클래스
- `AzureSTTRecognizer`

## 주요 메서드
- `start_recognition()`: 연속 인식 시작
- `write_audio(audio_bytes)`: PCM 오디오 프레임 입력
- `stop_recognition()`: 연속 인식 중지
- `close()`: 스트림/리소스 정리

## 입력 오디오 포맷
- 기본값: `16kHz`, `16bit`, `mono`, `PCM`
- 생성자 인자로 `sample_rate`, `bits_per_sample`, `channels` 조정 가능

## 외부 의존성
- `azure-cognitiveservices-speech`
- 환경 변수: `AZURE_SPEECH_KEY`, `AZURE_SPEECH_REGION`

## 통합 시 주의사항
- 이 모듈은 STT 전용이므로 `rag_module/`에 두지 않고 상위 모듈(`stt_module.py`)로 두는 현재 위치가 적절합니다.
- 콜백 내부에서 예외가 발생하지 않도록 상위 호출부에서 보호 로깅을 권장합니다.
