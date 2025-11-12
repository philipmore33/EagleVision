"""Serviços de LangChain/OpenAI para construir respostas com contexto Pinecone."""

from typing import List, Dict, Any

from openai import OpenAI

from base.config import get_settings
from base.utils.embeddings import embed_texts
from app.services.pinecone_service import query_index

settings = get_settings()
openai_client = OpenAI(api_key=settings.openai_api_key)


def _build_system_prompt() -> str:
    """Prompt estático alinhado com a persona Eagle Vision."""

    return (
        "Tu és Eagle Vision, assistente interno da Optima.ai.\n"
        "Responde sempre em português de Portugal, de forma clara e objetiva.\n"
        "Regras:\n"
        "1️⃣ Cita sempre as fontes (título, origem, link).\n"
        "2️⃣ Se não houver dados, diz claramente que não há.\n"
        "3️⃣ Inclui no final: \"Resumo das fontes\" listando os documentos usados.\n"
        "4️⃣ Usa linguagem formal e concisa, sem suposições."
    )


def _build_context(matches: List[Dict[str, Any]]) -> str:
    """Converter matches Pinecone em bloco de contexto textual."""

    context_lines: List[str] = []
    for match in matches:
        metadata = match.get("metadata", {})
        line = f"Score: {match.get('score', 0)} | Fonte: {metadata.get('source_table')} | Texto: {metadata.get('fields')}"
        context_lines.append(line)
    return "\n".join(context_lines)


def _extract_sources(matches: List[Dict[str, Any]]) -> List[str]:
    """Extrair referências humanas (título/origem/link) para citação no frontend."""

    sources: List[str] = []
    for match in matches:
        metadata = match.get("metadata", {})
        fields = metadata.get("fields", {})
        title = fields.get("Title") or fields.get("Mission name") or "Sem título"
        origin = metadata.get("source_table", "Desconhecido")
        link = metadata.get("url") or fields.get("url") or "Sem link"
        sources.append(f"{title} — {origin} — {link}")
    return sources


def generate_answer(question: str, index_name: str, top_k: int = 5) -> Dict[str, Any]:
    """Pipeline completo de QA (embed -> search -> LLM), alinhado com docs/API.md."""

    question_vector = embed_texts([question])[0]
    matches = query_index(index_name=index_name, vector=question_vector, top_k=top_k)
    context = _build_context(matches)
    sources = _extract_sources(matches)
    user_prompt = (
        "Contexto disponível:\n"
        f"{context}\n\n"
        "Pergunta:\n"
        f"{question}\n\n"
        "Gera uma resposta seguindo estritamente as regras fornecidas."
    )
    response = openai_client.chat.completions.create(
        model=settings.llm_model,
        messages=[
            {"role": "system", "content": _build_system_prompt()},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
    )
    answer_text = response.choices[0].message.content if response.choices else ""
    return {"answer": answer_text, "sources": sources}
