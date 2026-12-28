<div align="center">

<img width="100%" src="assets/banner.svg" alt="Conciliador fiscal CSV, por Guilherme Maciel" />

<br/>

<a href="https://github.com/Maciel-hub/conciliador-fiscal-csv/actions/workflows/testes.yml"><img src="https://github.com/Maciel-hub/conciliador-fiscal-csv/actions/workflows/testes.yml/badge.svg" alt="testes" /></a>
<img src="https://img.shields.io/badge/Python-171321?style=flat-square&logo=python&logoColor=6EE7FF" alt="Python" />
<img src="https://img.shields.io/badge/Sem%20dependências-171321?style=flat-square&logo=checkmarx&logoColor=9B7BFF" alt="Sem dependências" />
<img src="https://img.shields.io/badge/Licença%20MIT-171321?style=flat-square&logo=opensourceinitiative&logoColor=FF4D9D" alt="Licença MIT" />

</div>

# Conciliador fiscal CSV

Preenche o **CST** e a **classificação tributária de IBS/CBS** em um CSV exportado do ERP, usando a planilha devolvida pela contabilidade.

*Fills Brazilian IBS/CBS tax codes into an ERP product export without altering the rest of the file.*

## O problema

A contabilidade devolve a tributação em uma planilha separada. Copiar à mão é lento, e abrir o CSV no Excel costuma remover zeros à esquerda (`000001` vira `1`) e mudar o formato, o que faz o ERP recusar a importação.

## O que ele faz

- Cruza os arquivos pelo código do produto (`000101` e `101` são o mesmo item).
- Recupera os zeros à esquerda do CST (3 dígitos) e da classificação (6 dígitos).
- Mantém codificação, separador, aspas, quebras de linha e as outras colunas.
- Aceita aspas soltas em descrições, como `TUBO 1/2" PVC`.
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

### Opções

| Opção | Padrão | Para que serve |
|---|---|---|
| `-o`, `--saida` | obrigatória | Arquivo de saída; nunca sobrescreve as entradas |
| `--codigo` | `Codigo` | Coluna do código do produto |
| `--cst` | `IBSCBS_CST` | Coluna do CST |
| `--classificacao` | `IBSCBS_Classificacao` | Coluna da classificação tributária |

Os nomes das colunas precisam ser os mesmos nos dois arquivos; maiúsculas e minúsculas não importam.

### Códigos de saída

| Código | Significado |
|---|---|
| `0` | Tudo preenchido |
| `1` | Há produtos sem regra ou com conflito |
| `2` | Erro de leitura, de coluna ou de parâmetro |

## Como funciona

```mermaid
flowchart LR
    A[Exportação do ERP] --> C[Cruza pelo código]
    B[Planilha da contabilidade] --> C
    C --> D[CSV preenchido]
    C --> E[Sem regra e conflitos]
```

**Por que não usar o módulo `csv` do Python?** Ele reescreve o arquivo inteiro e pode mudar aspas e quebras de linha. Aqui o texto original de cada campo é guardado, e só as duas colunas fiscais são trocadas.

## Estrutura

```text
conciliador.py   leitura, cruzamento e linha de comando
exemplos/        arquivos fictícios para testar
tests/           testes automáticos
```

## Testes

```bash
python -m unittest discover -s tests -v
```

## Limites

A ferramenta copia as regras informadas; não valida se a tributação está correta. Essa definição é da contabilidade. Os exemplos são fictícios.

## Histórico

As mudanças de cada versão estão no [CHANGELOG](CHANGELOG.md).

## Autoria

Criado por **[Guilherme Maciel](https://github.com/Maciel-hub)**. Licença [MIT](LICENSE): você pode usar, modificar e distribuir, desde que mantenha o aviso de copyright e a licença nas cópias.

---

<div align="center">

<a href="https://github.com/Maciel-hub"><img src="https://img.shields.io/badge/Feito%20por-Guilherme%20Maciel-171321?style=for-the-badge&logo=github&logoColor=FFFFFF&labelColor=171321&color=9B7BFF" alt="Feito por Guilherme Maciel" /></a>

</div>
