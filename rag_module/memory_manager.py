from .summarizer import ConversationSummarizer
from .embedder import TextEmbedder
from .search_service import MemorySearchService
from datetime import datetime, timezone, timedelta
import uuid
import os

try:
    from zoneinfo import ZoneInfo
except Exception:
    ZoneInfo = None

class MemoryManager:
    """대화 메모리 통합 관리 시스템"""
    
    def __init__(self):
        """
        Azure OpenAI와 AI Search 초기화
        환경 변수가 설정되지 않은 경우 메모리 기능 비활성화
        """
        self.enabled = self._check_credentials()
        
        if self.enabled:
            try:
                self.summarizer = ConversationSummarizer()
                self.embedder = TextEmbedder()
                self.search_service = MemorySearchService()
                print("[MemoryManager] 메모리 시스템 활성화")
            except Exception as e:
                print(f"[MemoryManager] 초기화 실패: {type(e).__name__}")
                self.enabled = False
        else:
            print("[MemoryManager] 메모리 시스템 비활성화 (환경 변수 미설정)")
        if ZoneInfo is not None:
            try:
                self.kst = ZoneInfo("Asia/Seoul")
            except Exception:
                self.kst = timezone(timedelta(hours=9))
        else:
            self.kst = timezone(timedelta(hours=9))
    
    def _check_credentials(self) -> bool:
        """필수 환경 변수 확인"""
        required_vars = [
            "AZURE_OPENAI_KEY",
            "AZURE_OPENAI_ENDPOINT",
            "AZURE_SEARCH_ENDPOINT",
            "AZURE_SEARCH_KEY"
        ]
        
        for var in required_vars:
            if not os.getenv(var):
                return False
        return True
    
    def save_conversation(self, chat_history: str):
        """
        대화 종료 시 메모리 저장
        
        Args:
            chat_history: logs/chat_history.txt 내용
        """
        if not self.enabled:
            print("[MemoryManager] 메모리 저장 스킵 (시스템 비활성화)")
            return False
        
        if not chat_history or len(chat_history.strip()) < 10:
            print("[MemoryManager] 대화 내용이 너무 짧아 저장 스킵")
            return False
        
        try:
            print("[MemoryManager] 대화 요약 중...")
            
            # 1. 요약 생성
            summary_data = self.summarizer.summarize(chat_history)
            
            if not summary_data["summary"]:
                print("[MemoryManager] 요약 생성 실패, 저장 중단")
                return False
            
            # 2. 임베딩 생성 (요약문 기준)
            embedding = self.embedder.embed(summary_data["summary"])
            
            # 3. 문서 생성
            now_kst = datetime.now(self.kst)
            memory_doc = {
                "id": f"session-{now_kst.strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
                "summary": summary_data["summary"],
                "tags": summary_data["tags"],
                "mood": summary_data["mood"],
                "facts": summary_data["facts"],
                "timestamp": now_kst.isoformat(timespec="seconds"),
                "embedding": embedding
            }
            
            # 4. AI Search 업로드
            if not self.search_service.upload_memory(memory_doc):
                print("[MemoryManager] 메모리 저장 실패.")
                return False
            print("[MemoryManager] 메모리 저장 완료.")
            return True
            
        except Exception as e:
            print(f"[MemoryManager] 메모리 저장 오류: {type(e).__name__}")
            return False
    
    def retrieve_relevant_memories(self, current_context: str = "", top_k: int = 20) -> str:
        """
        현재 대화 맥락에 맞는 과거 기억 검색
        
        Args:
            current_context: 현재 대화 맥락 (비어있으면 최근 대화 검색)
            top_k: 검색할 메모리 개수 (기본 20개로 증가)
        
        Returns:
            포맷된 과거 대화 요약 문자열
        """
        if not self.enabled:
            return ""
        
        try:
            # 1. 쿼리 임베딩
            if not current_context:
                current_context = "최근 대화"
            
            query_embedding = self.embedder.embed(current_context)
            
            # 2. 검색
            memories = self.search_service.search_memories(query_embedding, top_k)
            
            # 3. 포맷팅 및 정렬 (시간순: 과거 -> 최신)
            if not memories:
                return ""
            
            # timestamp 기준 오름차순 정렬 (옛날 내용 -> 최신 내용 순서로 배치하여 AI가 최신 정보를 우선시하도록 유도)
            memories.sort(key=lambda x: x.get('timestamp', ''))
            
            formatted = "[과거 대화 기록 (시간순 정렬됨)]\n"
            for mem in memories:
                # 날짜 정보 추출 (YYYY-MM-DD)
                ts = mem.get('timestamp', '')[:10]
                summary = mem['summary']
                
                formatted += f"- [{ts}] {summary}\n"
                if mem.get('facts'):
                    formatted += f"  (핵심 사실: {', '.join(mem['facts'])})\n"
            
            formatted += "\n---\n"
            
            print(f"[MemoryManager] 과거 기억 {len(memories)}개 검색됨")
            return formatted
        
        except Exception as e:
            print(f"[MemoryManager] 메모리 검색 오류: {type(e).__name__}")
            return ""
