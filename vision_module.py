import os
import asyncio
import random
import time
from openai import AzureOpenAI

class VisionAnalyzer:
    """
    Azure OpenAI (GPT-4o) 기반의 시각 정보 분석 모듈.
    이미지를 분석하고, 분석 지연 시간 동안 사용할 'Filler(추임새)' 멘트를 제공합니다.
    """

    def __init__(self):
        self.api_key = os.getenv("AZURE_OPENAI_KEY")
        self.endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        self.deployment = os.getenv("AZURE_OPENAI_VISION_DEPLOYMENT", "gpt-4o-mini-2") 

        # Filler 중복 방지 및 쿨다운 관리
        self.last_filler = ""
        self.last_filler_time = 0
        self.filler_cooldown = 15.0

        if not self.api_key or not self.endpoint:
            print("[VisionAnalyzer] Azure OpenAI 환경변수가 설정되지 않았습니다.")
            self.client = None
        else:
            self.client = AzureOpenAI(
                api_key=self.api_key,
                azure_endpoint=self.endpoint,
                api_version="2024-02-01"
            )

    def get_filler_phrase(self) -> str | None:
        """
        이미지 분석 요청 직후, 공백을 메우기 위해 AI가 말할 '추임새'를 반환합니다.
        
        Returns:
            str: "잠시만, 확인해볼게." 같은 멘트
            None: 쿨다운 중이거나 너무 자주 요청된 경우
        """
        now = time.time()
        if now - self.last_filler_time < self.filler_cooldown:
            return None

        candidates = [
            "잠깐만, 확인해볼게.",
            "좋아, 지금 확인해볼게.",
            "잠깐만, 보고 바로 말해줄게.",
            "오케이, 확인하고 바로 알려줄게.",
            "화면 좀 볼게, 잠시만.",
            "어디 보자, 잠깐만 기다려봐.",
            "음, 확인 중이야.",
            "잠시만, 자세히 볼게.",
            "오, 한번 봐볼까?",
        ]
        
        available = [c for c in candidates if c != self.last_filler] or candidates
        chosen = random.choice(available)
        
        self.last_filler = chosen
        self.last_filler_time = now
        return chosen

    async def analyze_image(self, image_base64: str) -> dict:
        """
        Base64 인코딩된 이미지를 분석하여 구조화된 정보를 반환합니다.
        """
        if not self.client:
            return {"error": "Azure Client not initialized"}

        prompt = (
            "이미지를 자세히 분석해서 한국어로 작성해.\n"
            "아래 7개 필드 형식만 출력 (설명은 구체적으로):\n"
            "SUBJECT: (주요 인물/사물)\n"
            "EXPRESSION: (표정/감정 신호, 불명확하면 불명확)\n"
            "COLOR: (주요 색감/톤, 불명확하면 불명확)\n"
            "ACTION: (무엇을 하는 중인지)\n"
            "TEXT: (보이는 글자, 없으면 없음)\n"
            "DESCRIPTION: (화면의 상황이나 내용을 2~3문장으로 자세히 묘사)\n"
            "CONFIDENCE: (0.0~1.0)\n"
        )

        try:
            response = await asyncio.to_thread(
                self.client.chat.completions.create,
                model=self.deployment,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"}
                            }
                        ]
                    }
                ],
                max_tokens=300
            )

            raw_content = response.choices[0].message.content or ""
            kv = self._parse_vision_kv(raw_content)
            normalized = self._normalize_vision_description(kv)

            return {
                "raw": raw_content,
                "normalized": normalized,
                "kv": kv
            }

        except Exception as e:
            print(f"[VisionAnalyzer] 분석 중 오류 발생: {type(e).__name__}")
            return {"error": "Vision analysis failed"}

    def _parse_vision_kv(self, raw: str) -> dict:
        lines = [line.strip() for line in (raw or "").splitlines() if line.strip()]
        kv = {}
        for line in lines:
            if ":" not in line:
                continue
            key, value = line.split(":", 1)
            kv[key.strip().upper()] = value.strip()
        return kv

    def _normalize_vision_description(self, kv: dict) -> str:
        description = kv.get("DESCRIPTION", "")
        subject = kv.get("SUBJECT", "")
        expression = kv.get("EXPRESSION", "")
        color = kv.get("COLOR", "")
        action = kv.get("ACTION", "")
        text_in_image = kv.get("TEXT", "")
        confidence = kv.get("CONFIDENCE", "")

        parts = []
        if description:
            parts.append(f"상세 묘사: {description}")
        if subject:
            parts.append(f"주요 대상: {subject}")
        if expression:
            parts.append(f"표정/감정 신호: {expression}")
        if color:
            parts.append(f"색감/톤: {color}")
        if action:
            parts.append(f"행동: {action}")
        if text_in_image:
            parts.append(f"이미지 텍스트: {text_in_image}")
        if confidence:
            parts.append(f"신뢰도: {confidence}")

        return "\n".join(parts) if parts else "분석 결과 없음"
