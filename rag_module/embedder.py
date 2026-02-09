from openai import AzureOpenAI
import os

class TextEmbedder:
    """Azure OpenAI Embedding을 사용한 텍스트 벡터화 엔진"""
    
    def __init__(self):
        self.client = AzureOpenAI(
            api_key=os.getenv("AZURE_OPENAI_KEY"),
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_version="2024-02-01"
        )
        self.deployment = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-small")
    
    def embed(self, text: str) -> list[float]:
        """
        텍스트를 1536차원 벡터로 변환
        
        Args:
            text: 임베딩할 텍스트
        
        Returns:
            1536차원 벡터 리스트
        """
        try:
            if not text or not text.strip():
                raise ValueError("Embedding input text is empty")

            response = self.client.embeddings.create(
                model=self.deployment,
                input=text
            )
            return response.data[0].embedding
        
        except Exception as e:
            print(f"❌ 임베딩 생성 실패: {e}")
            raise RuntimeError(f"Embedding generation failed: {e}") from e
