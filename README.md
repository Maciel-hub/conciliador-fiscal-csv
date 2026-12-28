# Conciliador fiscal CSV

![testes](https://github.com/Maciel-hub/conciliador-fiscal-csv/actions/workflows/testes.yml/badge.svg)

Preenche o **CST** e a **classificação tributária de IBS/CBS** em um CSV exportado do ERP, usando a planilha devolvida pela contabilidade.

*Fills Brazilian IBS/CBS tax codes into an ERP product export without altering the rest of the file.*

## O problema

A contabilidade devolve a tributação em uma planilha separada. Copiar à mão é lento, e abrir o CSV no Excel costuma remover zeros à esquerda (`000001` vira `1`) e mudar o formato, o que faz o ERP recusar a importação.

## O que ele faz

- Cruza os arquivos pelo código do produto (`000101` e `101` são o mesmo item).
- Recupera os zeros à esquerda do CST (3 dígitos) e da classificação (6 dígitos).
- Mantém codificação, separador, aspas, quebras de linha e as outras colunas.
- Lista produtos **sem regra** e com **regras conflitantes**, sem preenchê-los.

## Como usar

Requer Python 3.10 ou mais recente, sem dependências.

```bash
python conciliador.py exemplos/exportacao.csv exemplos/contabilidade.csv -o saida.csv
```

```text
Preenchidos: 2
Sem regra:   1 ['000104']
Conflitos:   1 ['000103']
```

Para outros nomes de coluna, use `--codigo`, `--cst` e `--classificacao`. O programa termina com código `0` (tudo preenchido), `1` (há pendências) ou `2` (erro).

## Testes

```bash
python -m unittest discover -s tests -v
```

## Limites

A ferramenta copia as regras informadas; não valida se a tributação está correta. Essa definição é da contabilidade. Os exemplos são fictícios.
