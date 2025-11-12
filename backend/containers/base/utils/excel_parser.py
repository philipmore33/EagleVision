# Importa io para manipular streams de bytes em memória.
import io
# Importa List e Dict para tipagem dos retornos.
from typing import List, Dict, Any
# Importa pandas para ler ficheiros CSV e Excel.
import pandas as pd
# Importa uuid4 para gerar identificadores únicos.
from uuid import uuid4
# Importa as configurações partilhadas para aceder ao mapeamento de índices.
from base.config import get_settings


# Obtém as configurações globais para determinar índices e parâmetros.
settings = get_settings()


# Define uma função auxiliar para detetar se o ficheiro é CSV.
def _is_csv(filename: str) -> bool:
    # Converte o nome para minúsculas e verifica a extensão.
    return filename.lower().endswith(".csv")


# Define uma função auxiliar para detetar se o ficheiro é Excel.
def _is_excel(filename: str) -> bool:
    # Converte o nome para minúsculas e verifica extensões xlsx ou xls.
    return filename.lower().endswith(".xlsx") or filename.lower().endswith(".xls")


# Define a função principal que converte o conteúdo tabular em documentos textuais.
def parse_tabular_file(filename: str, file_bytes: bytes) -> List[Dict[str, Any]]:
    # Inicializa uma lista para armazenar os documentos resultantes.
    documents: List[Dict[str, Any]] = []
    # Cria um buffer de bytes em memória a partir do conteúdo recebido.
    buffer = io.BytesIO(file_bytes)
    # Verifica se o ficheiro é CSV e lê o conteúdo adequadamente.
    if _is_csv(filename):
        # Lê o CSV usando pandas com detecção automática de encoding.
        dataframe = pd.read_csv(buffer)
    # Caso contrário verifica se é um ficheiro Excel suportado.
    elif _is_excel(filename):
        # Lê o Excel usando pandas, assumindo a primeira folha.
        dataframe = pd.read_excel(buffer)
    else:
        # Se o formato não for suportado, lança um erro claro.
        raise ValueError(f"Formato não suportado para o ficheiro: {filename}")
    # Substitui valores nulos por strings vazias para facilitar concatenações.
    dataframe = dataframe.fillna("")
    # Itera por cada linha e índice do DataFrame.
    for index, row in dataframe.iterrows():
        # Converte a linha para um dicionário simples de coluna: valor.
        row_dict = row.to_dict()
        # Constrói uma lista de segmentos "Coluna: Valor" ignorando vazios.
        segments = [f"{column}: {value}".strip() for column, value in row_dict.items() if value != ""]
        # Junta os segmentos com quebras de linha para formar o corpo textual.
        text = "\n".join(segments)
        # Extrai URL se existir campo com nome variante.
        url = row_dict.get("url") or row_dict.get("URL") or ""
        # Constrói o dicionário de metadados dinâmico com a linha original.
        metadata = {
            "source_table": filename,
            "row_index": int(index),
            "url": url,
            "fields": row_dict,
        }
        # Adiciona o documento final à lista com id único, texto e metadados.
        documents.append(
            {
                "id": str(uuid4()),
                "text": text,
                "metadata": metadata,
            }
        )
    # Retorna a lista com todos os documentos prontos para embedding.
    return documents
