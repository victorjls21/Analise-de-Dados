import json
from pathlib import Path


def salvar_json(registros: list[dict], caminho_arquivo: str | Path) -> None:
    caminho = Path(caminho_arquivo)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump({"users": registros}, f, ensure_ascii=False, indent=2)
