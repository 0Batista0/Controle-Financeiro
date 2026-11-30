"""Leitores por formato, escolhidos por Simple Factory."""
import csv
import json
import re
from pathlib import Path

from financeiro.aplicacao.portas import CriadorLeitores, Leitor
from financeiro.dominio.erros import ErroDeDominio


class LeitorCSV(Leitor):
    def ler(self, caminho):
        with open(caminho, newline="", encoding="utf-8-sig") as arquivo:
            return list(csv.DictReader(arquivo))


class LeitorJSON(Leitor):
    def ler(self, caminho):
        dados = json.loads(Path(caminho).read_text(encoding="utf-8"))
        if not isinstance(dados, list) or not all(isinstance(d, dict) for d in dados):
            raise ErroDeDominio("O JSON deve ser uma lista de objetos.")
        return dados


class LeitorOFX(Leitor):
    """Leitura simplificada: apenas os blocos <STMTTRN>."""

    def ler(self, caminho):
        texto = Path(caminho).read_text(encoding="utf-8", errors="replace")
        blocos = re.findall(r"<STMTTRN>(.*?)</STMTTRN>", texto, re.S | re.I)
        return [{k.upper(): v.strip()
                 for k, v in re.findall(r"<(\w+)>([^<\r\n]+)", bloco)} for bloco in blocos]


class CriadorLeitor(CriadorLeitores):
    LEITORES = {".csv": LeitorCSV, ".json": LeitorJSON, ".ofx": LeitorOFX}

    def criar(self, caminho):
        if not Path(caminho).is_file():
            raise ErroDeDominio(f"Arquivo não encontrado: {caminho}")
        extensao = Path(caminho).suffix.lower()
        if extensao not in self.LEITORES:
            raise ErroDeDominio(f"Formato de arquivo não suportado: {extensao or caminho}")
        return self.LEITORES[extensao]()
