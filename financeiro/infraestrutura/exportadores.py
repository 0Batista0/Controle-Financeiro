"""Factory Method: `exportar` fixa o fluxo; cada subclasse cria o seu documento."""
import csv
import html
import io
from abc import ABC, abstractmethod
from pathlib import Path

from financeiro.aplicacao.portas import Exportador


class Documento(ABC):
    @abstractmethod
    def cabecalho(self, titulo, colunas): ...

    @abstractmethod
    def linha(self, valores): ...

    @abstractmethod
    def rodape(self, resumo): ...

    @abstractmethod
    def bytes(self) -> bytes: ...


class ExportadorRelatorio(Exportador):
    def exportar(self, relatorio, destino):
        documento = self.criar_documento()
        documento.cabecalho(relatorio.titulo, relatorio.colunas)
        for linha in relatorio.linhas:
            documento.linha(linha)
        documento.rodape(relatorio.resumo)
        destino = Path(destino)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(documento.bytes())

    @abstractmethod
    def criar_documento(self) -> Documento: ...


class _DocumentoCSV(Documento):
    def __init__(self):
        self.buffer = io.StringIO()
        self.escritor = csv.writer(self.buffer)

    def cabecalho(self, titulo, colunas):
        self.escritor.writerow([titulo])
        self.escritor.writerow(colunas)

    def linha(self, valores):
        # Evita que planilhas interpretem texto como fórmula.
        self.escritor.writerow(
            ["'" + v if v.startswith(("=", "+", "-", "@")) else v for v in valores])

    def rodape(self, resumo):
        self.escritor.writerow([resumo])

    def bytes(self):
        return self.buffer.getvalue().encode("utf-8-sig")


class _DocumentoHTML(Documento):
    def __init__(self):
        self.partes = ['<!doctype html><html lang="pt-br"><meta charset="utf-8">']

    def _tr(self, valores, tag):
        celulas = "".join(f"<{tag}>{html.escape(v)}</{tag}>" for v in valores)
        self.partes.append(f"<tr>{celulas}</tr>")

    def cabecalho(self, titulo, colunas):
        self.partes.append(f"<h1>{html.escape(titulo)}</h1><table border=1>")
        self._tr(colunas, "th")

    def linha(self, valores):
        self._tr(valores, "td")

    def rodape(self, resumo):
        self.partes.append(f"</table><p>{html.escape(resumo)}</p></html>")

    def bytes(self):
        return "\n".join(self.partes).encode("utf-8")


class _DocumentoPDF(Documento):
    """PDF de texto simples, sem bibliotecas externas, com paginação."""
    LINHAS_POR_PAGINA = 50

    def __init__(self):
        self.textos = []

    def cabecalho(self, titulo, colunas):
        self.textos += [titulo, " | ".join(colunas)]

    def linha(self, valores):
        self.textos.append(" | ".join(valores))

    def rodape(self, resumo):
        self.textos += [""] + resumo.split(" | ")

    def bytes(self):
        n = self.LINHAS_POR_PAGINA
        paginas = [self.textos[i:i + n] for i in range(0, len(self.textos), n)]
        objetos = [b"<< /Type /Catalog /Pages 2 0 R >>", b"",
                   b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica "
                   b"/Encoding /WinAnsiEncoding >>"]
        filhos = []
        for pagina in paginas:
            comandos = [b"BT /F1 9 Tf 14 TL 40 800 Td"]
            for texto in pagina:
                seguro = (texto.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
                          .encode("cp1252", "replace"))
                comandos.append(b"(" + seguro + b") '")
            fluxo = b"\n".join(comandos + [b"ET"])
            numero = len(objetos) + 1
            filhos.append(f"{numero} 0 R")
            objetos.append(
                (f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
                 f"/Resources << /Font << /F1 3 0 R >> >> /Contents {numero + 1} 0 R >>").encode())
            objetos.append(b"<< /Length %d >>\nstream\n" % len(fluxo) + fluxo + b"\nendstream")
        objetos[1] = (f"<< /Type /Pages /Kids [{' '.join(filhos)}] "
                      f"/Count {len(filhos)} >>").encode()
        saida, posicoes = bytearray(b"%PDF-1.4\n"), []
        for numero, corpo in enumerate(objetos, start=1):
            posicoes.append(len(saida))
            saida += b"%d 0 obj\n" % numero + corpo + b"\nendobj\n"
        xref = len(saida)
        saida += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objetos) + 1)
        saida += b"".join(b"%010d 00000 n \n" % p for p in posicoes)
        saida += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (
            len(objetos) + 1, xref)
        return bytes(saida)


class ExportadorCSV(ExportadorRelatorio):
    def criar_documento(self):
        return _DocumentoCSV()


class ExportadorHTML(ExportadorRelatorio):
    def criar_documento(self):
        return _DocumentoHTML()


class ExportadorPDF(ExportadorRelatorio):
    def criar_documento(self):
        return _DocumentoPDF()
