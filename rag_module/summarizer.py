from openai import AzureOpenAI
import json
import os


class ConversationSummarizer:
    """GPT-4o-mini를 사용한 대화 요약 엔진"""

    def __init__(self):
        self.client = AzureOpenAI(
            api_key=os.getenv("AZURE_OPENAI_KEY"),
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_version="2024-02-01",
        )
        self.deployment = os.getenv("AZURE_OPENAI_GPT_DEPLOYMENT", "gpt-4o-mini-2")

    def summarize(self, chat_history: str) -> dict:
        """
        대화 내역을 구조화된 요약으로 변환
        """
        prompt = f"""다음 대화를 분석하고 JSON 객체 하나만 출력해.
마크다운/코드블록/설명 문장은 금지.

필수 키:
- tags: 문자열 배열 (예: ["일정", "건강"])
- mood: 문자열 하나 ("긍정", "부정", "중립" 중 하나)
- summary: 2~3문장 요약 문자열
- facts: 문자열 배열 (핵심 사실들, 없으면 [])

대화 내역:
{chat_history}
"""

        try:
            response = self.client.chat.completions.create(
                model=self.deployment,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_tokens=500,
            )

            raw_summary = response.choices[0].message.content or ""
            parsed = self._parse_summary_json(raw_summary)
            if parsed["summary"]:
                return parsed

            # Fallback for older/loose model outputs.
            return self._parse_summary_legacy(raw_summary)

        except Exception as e:
            print(f"❌ 요약 생성 실패: {e}")
            return {
                "tags": [],
                "mood": "중립",
                "summary": "요약 생성 실패",
                "facts": [],
                "raw_text": "",
            }

    def _strip_code_fence(self, text: str) -> str:
        stripped = text.strip()
        if stripped.startswith("```"):
            lines = stripped.splitlines()
            if len(lines) >= 3:
                return "\n".join(lines[1:-1]).strip()
        return stripped

    def _normalize_list(self, value) -> list[str]:
        if isinstance(value, list):
            return [str(v).strip() for v in value if str(v).strip()]
        if isinstance(value, str):
            return [value.strip()] if value.strip() else []
        return []

    def _parse_summary_json(self, raw: str) -> dict:
        cleaned = self._strip_code_fence(raw)
        try:
            data = json.loads(cleaned)
            tags = self._normalize_list(data.get("tags", []))
            mood = str(data.get("mood", "중립")).strip() or "중립"
            summary = str(data.get("summary", "")).strip()
            facts = self._normalize_list(data.get("facts", []))

            return {
                "tags": tags,
                "mood": mood,
                "summary": summary,
                "facts": facts,
                "raw_text": raw,
            }
        except Exception:
            return {
                "tags": [],
                "mood": "중립",
                "summary": "",
                "facts": [],
                "raw_text": raw,
            }

    def _parse_summary_legacy(self, raw: str) -> dict:
        """기존 마크다운 형식 요약 파싱 fallback."""
        tags = []
        if "**주제 태그**:" in raw:
            tag_line = raw.split("**주제 태그**:")[1].split("\n")[0]
            tags = [t.strip("#").strip() for t in tag_line.split() if t.startswith("#")]

        mood = "중립"
        if "**감정**:" in raw:
            mood_line = raw.split("**감정**:")[1].split("\n")[0].strip()
            mood = mood_line.replace("[", "").replace("]", "").strip() or "중립"

        summary = ""
        if "**핵심 요약**:" in raw:
            summary_section = raw.split("**핵심 요약**:")[1]
            if "**중요 사실**" in summary_section:
                summary = summary_section.split("**중요 사실**")[0].strip()
            else:
                summary = summary_section.strip()

        facts = []
        if "**중요 사실**" in raw:
            facts_section = raw.split("**중요 사실**")[1]
            for line in facts_section.split("\n"):
                line = line.strip()
                if line.startswith("-"):
                    fact = line.strip("- ").strip()
                    if fact:
                        facts.append(fact)

        return {
            "tags": tags,
            "mood": mood,
            "summary": summary,
            "facts": facts,
            "raw_text": raw,
        }
