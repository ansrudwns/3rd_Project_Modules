"""
Azure Speech SDK 기반 STT(Speech-to-Text) 모듈

이 모듈은 Azure Speech SDK를 사용하여 오디오 스트림을 텍스트로 변환합니다.
실시간 음성 인식을 지원하며, 콜백 기반으로 인식 결과를 처리할 수 있습니다.

사용 예제:
    from stt_module import AzureSTTRecognizer
    
    # 인식기 생성
    recognizer = AzureSTTRecognizer(
        api_key="your-azure-speech-key",
        region="koreacentral",
        language="ko-KR"
    )
    
    # 콜백 설정
    def on_text_recognized(text):
        print(f"인식된 텍스트: {text}")
        
    recognizer.on_recognized = on_text_recognized
    
    # 음성 인식 시작
    recognizer.start_recognition()
    
    # 오디오 데이터 전달 (16kHz, 16bit, mono PCM)
    recognizer.write_audio(audio_bytes)
    
    # 종료
    recognizer.stop_recognition()

필수 환경 변수:
    AZURE_SPEECH_KEY: Azure Speech Service API 키
    AZURE_SPEECH_REGION: Azure 리전 (예: koreacentral)
"""

import azure.cognitiveservices.speech as speechsdk
import os
from typing import Callable, Optional


class AzureSTTRecognizer:
    """Azure Speech SDK를 사용한 실시간 음성 인식기"""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        region: Optional[str] = None,
        language: str = "ko-KR",
        sample_rate: int = 16000,
        bits_per_sample: int = 16,
        channels: int = 1
    ):
        """
        Azure STT 인식기 초기화
        
        Args:
            api_key: Azure Speech API 키 (없으면 환경 변수 AZURE_SPEECH_KEY 사용)
            region: Azure 리전 (없으면 환경 변수 AZURE_SPEECH_REGION 사용)
            language: 인식 언어 (기본값: ko-KR)
            sample_rate: 오디오 샘플링 레이트 (기본값: 16000)
            bits_per_sample: 샘플당 비트 수 (기본값: 16)
            channels: 채널 수 (기본값: 1 - 모노)
        """
        # 환경 변수에서 자격 증명 읽기
        self.api_key = api_key or os.getenv('AZURE_SPEECH_KEY')
        self.region = region or os.getenv('AZURE_SPEECH_REGION')
        
        if not self.api_key or not self.region:
            raise ValueError(
                "Azure Speech 자격 증명이 필요합니다. "
                "api_key와 region을 전달하거나 환경 변수 "
                "AZURE_SPEECH_KEY, AZURE_SPEECH_REGION을 설정하세요."
            )
        
        self.language = language
        self.sample_rate = sample_rate
        self.bits_per_sample = bits_per_sample
        self.channels = channels
        
        # 콜백 함수
        self.on_recognized: Optional[Callable[[str], None]] = None
        self.on_recognizing: Optional[Callable[[str], None]] = None
        
        # Azure Speech 설정
        self.speech_config = speechsdk.SpeechConfig(
            subscription=self.api_key,
            region=self.region
        )
        self.speech_config.speech_recognition_language = self.language
        
        # Push Audio Stream 생성
        stream_format = speechsdk.audio.AudioStreamFormat(
            samples_per_second=self.sample_rate,
            bits_per_sample=self.bits_per_sample,
            channels=self.channels
        )
        self.push_stream = speechsdk.audio.PushAudioInputStream(stream_format=stream_format)
        
        # Audio Config
        audio_config = speechsdk.audio.AudioConfig(stream=self.push_stream)
        
        # Speech Recognizer 생성
        self.recognizer = speechsdk.SpeechRecognizer(
            speech_config=self.speech_config,
            audio_config=audio_config
        )
        
        # 콜백 연결
        self.recognizer.recognized.connect(self._on_recognized_internal)
        self.recognizer.recognizing.connect(self._on_recognizing_internal)
        
        self._is_running = False
    
    def _on_recognized_internal(self, evt):
        """인식 완료 내부 콜백"""
        if evt.result.text and self.on_recognized:
            self.on_recognized(evt.result.text)
    
    def _on_recognizing_internal(self, evt):
        """인식 중 내부 콜백"""
        if evt.result.text and self.on_recognizing:
            self.on_recognizing(evt.result.text)
    
    def start_recognition(self):
        """연속 음성 인식 시작"""
        if not self._is_running:
            self.recognizer.start_continuous_recognition_async()
            self._is_running = True
            print(f"[STT] Azure STT 시작됨 (언어: {self.language}, 샘플링: {self.sample_rate}Hz)")
    
    def stop_recognition(self):
        """음성 인식 종료"""
        if self._is_running:
            self.recognizer.stop_continuous_recognition_async()
            self._is_running = False
            print("[STT] Azure STT 종료됨")
    
    def write_audio(self, audio_bytes: bytes):
        """
        오디오 데이터를 스트림에 전달
        
        Args:
            audio_bytes: PCM 오디오 바이트 (16kHz, 16bit, mono)
        """
        if self._is_running:
            self.push_stream.write(audio_bytes)
    
    def close(self):
        """리소스 정리"""
        self.stop_recognition()
        if self.push_stream:
            self.push_stream.close()


# 사용 편의를 위한 헬퍼 함수
def create_recognizer_from_env(language: str = "ko-KR") -> AzureSTTRecognizer:
    """
    환경 변수를 사용하여 STT 인식기 생성
    
    Args:
        language: 인식 언어 (기본값: ko-KR)
    
    Returns:
        AzureSTTRecognizer 인스턴스
    """
    return AzureSTTRecognizer(language=language)


if __name__ == "__main__":
    # 테스트 코드
    print("Azure STT 모듈 테스트")
    print("=" * 50)
    
    # 환경 변수 확인
    api_key = os.getenv('AZURE_SPEECH_KEY')
    region = os.getenv('AZURE_SPEECH_REGION')
    
    if not api_key or not region:
        print("[STT] 환경 변수를 설정하세요:")
        print("   - AZURE_SPEECH_KEY")
        print("   - AZURE_SPEECH_REGION")
    else:
        print(f"[STT] Azure Speech 자격 증명 확인됨 (Region: {region})")
        print("\n사용 예제:")
        print("""
recognizer = AzureSTTRecognizer()

def on_text(text):
    print(f"인식: {text}")

recognizer.on_recognized = on_text
recognizer.start_recognition()

# 오디오 데이터 전달
recognizer.write_audio(audio_bytes)

recognizer.stop_recognition()
        """)
