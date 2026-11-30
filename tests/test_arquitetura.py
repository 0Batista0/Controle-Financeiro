"""Verifica a regra de dependência lendo os imports com `ast`."""
import ast
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent / "financeiro"
PERMITIDO = {
    "dominio": {"dominio"},
    "aplicacao": {"dominio", "aplicacao"},
    "infraestrutura": {"dominio", "aplicacao", "infraestrutura"},
    "entrada": {"dominio", "aplicacao", "entrada", "composicao"},
}


def importados(arquivo):
    for no in ast.walk(ast.parse(arquivo.read_text(encoding="utf-8"))):
        if isinstance(no, ast.Import):
            nomes = [a.name for a in no.names]
        elif isinstance(no, ast.ImportFrom):
            assert no.level == 0, f"{arquivo}: use imports absolutos"
            nomes = [f"{no.module}.{a.name}" for a in no.names]
        else:
            continue
        for nome in nomes:
            partes = nome.split(".")
            if partes[0] == "financeiro" and len(partes) > 1:
                yield partes[1]


@pytest.mark.parametrize("camada", PERMITIDO)
def test_regra_de_dependencia(camada):
    violacoes = [f"{a.name} importa {alvo}"
                 for a in (RAIZ / camada).rglob("*.py")
                 for alvo in importados(a) if alvo not in PERMITIDO[camada]]
    assert violacoes == []


def test_nao_ha_modulos_soltos_alem_da_composicao():
    assert {a.name for a in RAIZ.glob("*.py")} == {"__init__.py", "composicao.py"}


def test_dominio_nao_usa_tecnologia_externa():
    for arquivo in (RAIZ / "dominio").glob("*.py"):
        texto = arquivo.read_text(encoding="utf-8")
        assert not any(f"import {m}" in texto for m in ("sqlite3", "csv", "json"))
