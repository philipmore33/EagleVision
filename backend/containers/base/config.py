# Importa a função lru_cache para memoização das configurações.
from functools import lru_cache
# Importa BaseSettings para ler variáveis de ambiente de forma tipada.
from pydantic_settings import BaseSettings
# Importa Field para definir valores por defeito e validações adicionais.
from pydantic import Field
# Importa Dict para tipar dicionários de strings.
from typing import Dict


# Define a classe Settings que herda de BaseSettings para gerir variáveis de ambiente.
class Settings(BaseSettings):
    # Define o segredo JWT usado na autenticação.
    jwt_secret: str = Field(default="changeme", alias="JWT_SECRET")
    # Define o algoritmo JWT utilizado para assinar tokens.
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    # Define a chave da API da OpenAI para chamadas de LLM e embeddings.
    openai_api_key: str = Field(default="sk-placeholder", alias="OPENAI_API_KEY")
    # Define a chave da API da Pinecone para operações de vetor.
    pinecone_api_key: str = Field(default="pc-placeholder", alias="PINECONE_API_KEY")
    # Define o ambiente da Pinecone (por exemplo, região).
    pinecone_env: str = Field(default="us-west1-gcp", alias="PINECONE_ENV")
    # Define o modelo LLM utilizado para geração de respostas.
    llm_model: str = Field(default="gpt-4o", alias="LLM_MODEL")
    # Define o modelo de embeddings utilizado para vetorização.
    embedding_model: str = Field(default="text-embedding-3-small", alias="EMBEDDING_MODEL")
    # Define o conteúdo JSON das credenciais Google em base64.
    google_credentials_json: str = Field(default="{}", alias="GOOGLE_CREDENTIALS_JSON")
    # Define a expressão cron para o agendador diário.
    scheduler_cron: str = Field(default="0 3 * * *", alias="SCHEDULER_CRON")
    # Define a URL base do frontend para CORS e callbacks.
    frontend_base_url: str = Field(default="http://localhost:5173", alias="FRONTEND_BASE_URL")
    # Define a URL base da API para geração de links internos.
    api_base_url: str = Field(default="http://localhost:8000", alias="API_BASE_URL")
    # Define o nome do índice Pinecone para a tabela de missões.
    pinecone_index_missions: str = Field(default="missions-index", alias="PINECONE_INDEX_MISSIONS")
    # Define o nome do índice Pinecone para a tabela de clientes.
    pinecone_index_client_pipeline: str = Field(default="client-pipeline-index", alias="PINECONE_INDEX_CLIENT_PIPELINE")
    # Define o nome do índice Pinecone para a tabela de suporte a missões.
    pinecone_index_mission_support: str = Field(default="mission-support-index", alias="PINECONE_INDEX_MISSION_SUPPORT")

    # Configuração interna para permitir aliases com letras minúsculas.
    class Config:
        # Permite atribuição por aliases ao carregar variáveis.
        allow_population_by_field_name = True
        # Permite que as variáveis sejam sensíveis a maiúsculas/minúsculas.
        case_sensitive = False

    # Cria uma propriedade que devolve o mapeamento de tabelas para índices.
    @property
    def index_mapping(self) -> Dict[str, str]:
        # Devolve um dicionário onde a chave é o nome lógico e o valor é o índice.
        return {
            "missions": self.pinecone_index_missions,
            "client_pipeline": self.pinecone_index_client_pipeline,
            "mission_support": self.pinecone_index_mission_support,
        }


# Usa memoização para carregar as settings apenas uma vez.
@lru_cache()
def get_settings() -> Settings:
    # Retorna uma instância de Settings que lê do ambiente.
    return Settings()
