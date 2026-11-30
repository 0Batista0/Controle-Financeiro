import csv
from pathlib import Path

import pytest

from financeiro.aplicacao.portas import Relatorio
from financeiro.dominio.erros import ErroDeDominio
from financeiro.infraestrutura import exportadores as ex
from financeiro.infraestrutura.importadores import CriadorImportador
from financeiro.infraestrutura.leitores import CriadorLeitor

EXEMPLOS = Path(__file__).resolve().parent.parent / "exemplos"


@pytest.mark.parametrize("arquivo,banco,primeiro", [
    ("bancox.csv", "bancox", 3000.0), ("bancoy.csv", "bancoy", 85.0)])
def test_ler_e_interpretar(arquivo, banco, primeiro):
    registros = CriadorLeitor().criar(EXEMPLOS / arquivo).ler(EXEMPLOS / arquivo)
    assert CriadorImportador().criar(banco).interpretar(registros)[0].valor == primeiro


def test_json(tmp_path):
    arquivo = tmp_path / "e.json"
    arquivo.write_text('[{"data":"2026-01-02","descricao":"a","valor":-3}]', encoding="utf-8")
    registros = CriadorLeitor().criar(arquivo).ler(arquivo)
    assert CriadorImportador().criar("bancox").interpretar(registros)[0].tipo == "despesa"


def test_ofx(tmp_path):
    arquivo = tmp_path / "e.ofx"
    arquivo.write_text("<STMTTRN>\n<DTPOSTED>20260102120000\n<TRNAMT>-9.50\n"
                       "<MEMO>Padaria\n</STMTTRN>", encoding="utf-8")
    registros = CriadorLeitor().criar(arquivo).ler(arquivo)
    movimento = CriadorImportador().criar("ofx").interpretar(registros)[0]
    assert (movimento.descricao, movimento.valor) == ("Padaria", 9.5)


def test_erros(tmp_path):
    (tmp_path / "e.xls").write_text("x")
    with pytest.raises(ErroDeDominio):
        CriadorLeitor().criar(tmp_path / "e.xls")
    with pytest.raises(ErroDeDominio):
        CriadorLeitor().criar(tmp_path / "nao.csv")
    with pytest.raises(ErroDeDominio):
        CriadorImportador().criar("outro")
    with pytest.raises(ErroDeDominio):
        CriadorImportador().criar("bancox").interpretar([{"data": "ontem"}])


RELATORIO = Relatorio("Maio", ("a", "b"), (("=1+1", "<x> (y)"),) * 120, "Saldo: 1")


def test_csv_neutraliza_formula(tmp_path):
    ex.ExportadorCSV().exportar(RELATORIO, tmp_path / "r.csv")
    with open(tmp_path / "r.csv", encoding="utf-8-sig", newline="") as f:
        assert list(csv.reader(f))[2][0] == "'=1+1"


def test_html_escapa(tmp_path):
    ex.ExportadorHTML().exportar(RELATORIO, tmp_path / "r.html")
    assert "&lt;x&gt;" in (tmp_path / "r.html").read_text(encoding="utf-8")


def test_pdf_pagina(tmp_path):
    ex.ExportadorPDF().exportar(RELATORIO, tmp_path / "r.pdf")
    conteudo = (tmp_path / "r.pdf").read_bytes()
    assert conteudo.startswith(b"%PDF") and b"/Count 3" in conteudo
