import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from backend.containers.base.utils.excel_parser import parse_tabular_file  # noqa: E402


def test_parse_tabular_file_creates_documents():
    filename = "Missions_2025-10-25.csv"
    content = b"Mission name,Status,url\nMissao Alfa,Ativa,https://notion.so/doc"
    documents = parse_tabular_file(filename, content)
    assert len(documents) == 1
    doc = documents[0]
    assert "Missao Alfa" in doc["text"]
    assert doc["metadata"]["source_table"] == filename
    assert doc["metadata"]["url"] == "https://notion.so/doc"
