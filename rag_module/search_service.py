from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SimpleField,
    SearchableField,
    SearchField,
    SearchFieldDataType,
    VectorSearch,
    VectorSearchProfile,
    HnswAlgorithmConfiguration,
)
from azure.search.documents.models import VectorizedQuery
from azure.core.credentials import AzureKeyCredential
from azure.core.exceptions import HttpResponseError, ResourceNotFoundError
import os


class MemorySearchService:
    """Azure AI Search based conversation memory store/search service."""

    def __init__(self):
        self.endpoint = os.getenv("AZURE_SEARCH_ENDPOINT")
        self.key = os.getenv("AZURE_SEARCH_KEY")
        self.index_name = os.getenv("AZURE_SEARCH_INDEX_NAME", "chat-memory")

        if not self.endpoint or not self.key:
            raise ValueError("AZURE_SEARCH_ENDPOINT or AZURE_SEARCH_KEY is missing")

        credential = AzureKeyCredential(self.key)
        self.index_client = SearchIndexClient(self.endpoint, credential)
        self.search_client = SearchClient(self.endpoint, self.index_name, credential)

        self._ensure_index_exists()

    def _ensure_index_exists(self):
        """Create index if missing."""
        try:
            self.index_client.get_index(self.index_name)
            print(f"✅ 인덱스 확인 완료: '{self.index_name}'")
        except ResourceNotFoundError:
            print(f"ℹ️ 인덱스 '{self.index_name}' 없음. 생성 중...")
            self._create_index()
            print(f"✅ 인덱스 생성 완료: '{self.index_name}'")
            self._reset_search_client()

    def _reset_search_client(self):
        self.search_client = SearchClient(
            self.endpoint,
            self.index_name,
            AzureKeyCredential(self.key),
        )

    def _is_missing_index_error(self, error: Exception) -> bool:
        if isinstance(error, ResourceNotFoundError):
            return True
        if isinstance(error, HttpResponseError) and getattr(error, "status_code", None) == 404:
            return True
        text = str(error).lower()
        return "index" in text and "not found" in text

    def _rebuild_index_and_client(self):
        """Recover from runtime index deletion."""
        try:
            self.index_client.get_index(self.index_name)
        except ResourceNotFoundError:
            print(f"⚠️ 인덱스 재건 필요: '{self.index_name}' 생성")
            self._create_index()
        self._reset_search_client()

    def _create_index(self):
        """Define and create search index schema."""
        fields = [
            SimpleField(name="id", type=SearchFieldDataType.String, key=True),
            SearchableField(name="summary", type=SearchFieldDataType.String),
            SearchableField(name="tags", type=SearchFieldDataType.String, filterable=True),
            SearchableField(name="mood", type=SearchFieldDataType.String, filterable=True),
            SearchableField(name="facts", type=SearchFieldDataType.String),
            SimpleField(
                name="timestamp",
                type=SearchFieldDataType.DateTimeOffset,
                filterable=True,
                sortable=True,
            ),
            SearchField(
                name="embedding",
                type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                vector_search_dimensions=1536,
                vector_search_profile_name="default-profile",
            ),
        ]

        vector_search = VectorSearch(
            profiles=[
                VectorSearchProfile(
                    name="default-profile",
                    algorithm_configuration_name="default-algo",
                )
            ],
            algorithms=[HnswAlgorithmConfiguration(name="default-algo")],
        )

        index = SearchIndex(
            name=self.index_name,
            fields=fields,
            vector_search=vector_search,
        )

        self.index_client.create_index(index)

    def _serialize_list_field(self, value, separator: str) -> str:
        if isinstance(value, list):
            cleaned = [str(item).strip() for item in value if str(item).strip()]
            return separator.join(cleaned)
        if isinstance(value, str):
            return value.strip()
        return ""

    def _deserialize_list_field(self, value, separator: str) -> list[str]:
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        if isinstance(value, str):
            return [item.strip() for item in value.split(separator) if item.strip()]
        return []

    def _escape_odata_string(self, value: str) -> str:
        # OData string literal escape: single quote -> doubled single quote.
        return value.replace("'", "''")

    def upload_memory(self, memory: dict):
        """Upload memory document."""
        try:
            memory["tags"] = self._serialize_list_field(memory.get("tags"), ", ")
            memory["facts"] = self._serialize_list_field(memory.get("facts"), " | ")

            print("📡 메모리 업로드:")
            print(f"   - ID: {memory['id']}")
            print(f"   - Tags: {memory.get('tags')} (type: {type(memory.get('tags'))})")
            print(f"   - Facts: {memory.get('facts')} (type: {type(memory.get('facts'))})")
            print(f"   - Summary: {memory['summary'][:50]}...")

            self.search_client.upload_documents([memory])
            print(f"✅ 메모리 저장 완료: {memory['id']}")
        except Exception as e:
            if self._is_missing_index_error(e):
                print("⚠️ 인덱스 없음 오류 - 복구 후 재시도")
                try:
                    self._rebuild_index_and_client()
                    self.search_client.upload_documents([memory])
                    print(f"✅ 메모리 저장 완료(재시도): {memory['id']}")
                    return
                except Exception as retry_error:
                    print(f"❌ 재시도 실패: {retry_error}")
                    return
            print(f"❌ 저장 오류: {e}")

    def _search_once(self, query_embedding: list[float], top_k: int = 3, filter_mood: str = None) -> list[dict]:
        vector_query = VectorizedQuery(
            vector=query_embedding,
            k_nearest_neighbors=top_k,
            fields="embedding",
        )

        mood_filter = None
        if filter_mood:
            safe_mood = self._escape_odata_string(filter_mood)
            mood_filter = f"mood eq '{safe_mood}'"

        results = self.search_client.search(
            search_text="",
            vector_queries=[vector_query],
            select=["summary", "tags", "mood", "facts", "timestamp"],
            filter=mood_filter,
        )

        memories = []
        for result in results:
            memories.append(
                {
                    "summary": result["summary"],
                    "tags": self._deserialize_list_field(result.get("tags", ""), ","),
                    "mood": result.get("mood", "알수없음"),
                    "facts": self._deserialize_list_field(result.get("facts", ""), "|"),
                    "timestamp": result.get("timestamp", ""),
                    "score": result.get("@search.score", 0),
                }
            )
        return memories

    def search_memories(self, query_embedding: list[float], top_k: int = 3, filter_mood: str = None) -> list[dict]:
        """Search relevant memories by vector similarity."""
        try:
            return self._search_once(query_embedding, top_k, filter_mood)
        except Exception as e:
            if self._is_missing_index_error(e):
                print("⚠️ 인덱스 없음 오류 - 복구 후 재시도")
                try:
                    self._rebuild_index_and_client()
                    return self._search_once(query_embedding, top_k, filter_mood)
                except Exception as retry_error:
                    print(f"❌ 재시도 실패: {retry_error}")
                    return []
            print(f"❌ 검색 오류: {e}")
            return []
