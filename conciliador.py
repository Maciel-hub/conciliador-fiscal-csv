# Autor: Guilherme Maciel | https://github.com/Maciel-hub
# Copyright (c) 2026 Guilherme Maciel
# SPDX-License-Identifier: MIT (este aviso deve ser mantido em todas as cópias)
"""Preenche CST e classificação de IBS/CBS em um CSV exportado do ERP.

Só os campos preenchidos mudam: codificação, separador, aspas, quebras de
linha e as demais colunas saem exatamente como entraram.
"""
import argparse
import sys
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Tabela:
    linhas: list      # cada linha é uma lista de campos crus (com aspas, se houver)
    finais: list      # quebra de linha original de cada linha
    separador: str
    codificacao: str

    @property
    def cabecalho(self):
        return [valor(c) for c in self.linhas[0]]

    def coluna(self, nome):
        nomes = [c.strip().lower() for c in self.cabecalho]
        if nome.strip().lower() not in nomes:
            raise ValueError(f"coluna '{nome}' não encontrada. Existentes: {', '.join(self.cabecalho)}")
        return nomes.index(nome.strip().lower())

    def salvar(self, caminho):
        texto = "".join(self.separador.join(l) + f for l, f in zip(self.linhas, self.finais))
        Path(caminho).write_bytes(texto.encode(self.codificacao))


@dataclass
class Relatorio:
    preenchidos: int = 0
    sem_regra: list = field(default_factory=list)
    conflitos: list = field(default_factory=list)


def valor(cru):
    """Valor de um campo cru, sem as aspas do CSV."""
    if len(cru) >= 2 and cru[0] == cru[-1] == '"':
        return cru[1:-1].replace('""', '"')
    return cru


def ler(caminho):
    dados = Path(caminho).read_bytes()
    if dados.startswith(b"\xef\xbb\xbf"):
        codificacao = "utf-8-sig"
    else:
        codificacao = "utf-8"
        try:
            dados.decode("utf-8")
        except UnicodeDecodeError:
            codificacao = "cp1252"  # comum em sistemas Windows
    texto = dados.decode(codificacao)
    if not texto.strip():
        raise ValueError(f"{caminho}: arquivo vazio")
    primeira = texto.splitlines()[0]
    separador = max(";,\t|", key=primeira.count)

    linhas, finais, linha, inicio, aspas, i = [], [], [], 0, False, 0
    while i < len(texto):
        c = texto[i]
        # Aspas só abrem no início do campo: em 'TUBO 1/2" PVC' são texto comum.
        if c == '"' and (aspas or i == inicio):
            aspas = not aspas
        elif c == '"' and texto[i - 1] == '"' and texto[inicio] == '"':
            aspas = True  # aspas duplicadas ("") dentro de um campo entre aspas
        elif not aspas and c == separador:
            linha.append(texto[inicio:i])
            inicio = i + 1
        elif not aspas and c in "\r\n":
            fim = "\r\n" if texto[i:i + 2] == "\r\n" else c
            linhas.append(linha + [texto[inicio:i]])
            finais.append(fim)
            linha = []
            i += len(fim)
            inicio = i
            continue
        i += 1
    if aspas:
        raise ValueError(f"{caminho}: aspas abertas e não fechadas")
    if linha or inicio < len(texto):
        linhas.append(linha + [texto[inicio:]])
        finais.append("")

    esperado = len(linhas[0])
    for n, l in enumerate(linhas, 1):
        if l != [""] and len(l) != esperado:
            raise ValueError(f"{caminho}: linha {n} tem {len(l)} campos, esperado {esperado}")
    return Tabela(linhas, finais, separador, codificacao)


def chave(codigo):
    """Normaliza o código do produto: '000123' e '123' são o mesmo item."""
    codigo = codigo.strip()
    if not codigo:
        return ""
    return codigo.lstrip("0") or "0" if codigo.isdigit() else codigo.upper()


def codigo_fiscal(texto, tamanho):
    """Devolve os zeros à esquerda que o Excel costuma remover."""
    texto = texto.strip()
    return texto.zfill(tamanho) if texto.isdigit() else texto


def conciliar(exportacao, regras, col_codigo, col_cst, col_class):
    r_cod, r_cst, r_cls = (regras.coluna(c) for c in (col_codigo, col_cst, col_class))
    e_cod, e_cst, e_cls = (exportacao.coluna(c) for c in (col_codigo, col_cst, col_class))
    rel, mapa, conflitos = Relatorio(), {}, set()

    for l in regras.linhas[1:]:
        if l == [""]:
            continue
        k = chave(valor(l[r_cod]))
        par = (codigo_fiscal(valor(l[r_cst]), 3), codigo_fiscal(valor(l[r_cls]), 6))
        if not k or not all(par):
            continue
        if mapa.setdefault(k, par) != par:
            conflitos.add(k)

    for l in exportacao.linhas[1:]:
        if l == [""]:
            continue
        codigo = valor(l[e_cod])
        k = chave(codigo)
        if k in conflitos:
            rel.conflitos.append(codigo)
        elif k not in mapa:
            rel.sem_regra.append(codigo or "(sem código)")
        else:
            for i, novo in zip((e_cst, e_cls), mapa[k]):
                l[i] = f'"{novo}"' if l[i].startswith('"') else novo
            rel.preenchidos += 1
    return rel


def main(argv=None):
    p = argparse.ArgumentParser(description="Preenche CST e classificação de IBS/CBS na exportação do ERP.")
    p.add_argument("--version", action="version", version="conciliador-fiscal-csv 1.1.0, por Guilherme Maciel (github.com/Maciel-hub)")
    p.add_argument("exportacao", help="CSV exportado do ERP")
    p.add_argument("regras", help="CSV devolvido pela contabilidade")
    p.add_argument("-o", "--saida", required=True, help="CSV de saída")
    p.add_argument("--codigo", default="Codigo")
    p.add_argument("--cst", default="IBSCBS_CST")
    p.add_argument("--classificacao", default="IBSCBS_Classificacao")
    a = p.parse_args(argv)
    if Path(a.saida).resolve() in (Path(a.exportacao).resolve(), Path(a.regras).resolve()):
        p.error("a saída não pode sobrescrever um arquivo de entrada")
    try:
        exp = ler(a.exportacao)
        rel = conciliar(exp, ler(a.regras), a.codigo, a.cst, a.classificacao)
        exp.salvar(a.saida)
    except (ValueError, OSError) as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 2
    print(f"Preenchidos: {rel.preenchidos}")
    print(f"Sem regra:   {len(rel.sem_regra)} {rel.sem_regra or ''}")
    print(f"Conflitos:   {len(rel.conflitos)} {rel.conflitos or ''}")
    return 1 if rel.sem_regra or rel.conflitos else 0


if __name__ == "__main__":
    sys.exit(main())
