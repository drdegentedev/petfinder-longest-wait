# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## O que é

Participação do Vinicius na competição Kaggle **PetFinder.my - AI Fur Good** (`petfinder-ai-fur-good`). Não é competição de leaderboard: a entrega é um sistema digital de arrecadação (site, app ou plugin) para o PetFinder.my, abrigos e resgatadores, julgado por writeup, vídeo, notebook e demo no ar. Prazo final: 28/02/2027 20:59 de Brasília.

`ACEITE.md` é a fonte de verdade de regras, datas, pesos da nota e checklist de entrega. Ler antes de qualquer decisão de escopo; marcar os itens ali quando concluídos. Se uma regra parecer ter mudado, reconferir na página oficial e corrigir o `ACEITE.md`, não este arquivo.

## Produto e arquitetura

Ideia escolhida (ADR-001, em `docs/decisions/`): um modelo prevê a distribuição de `AdoptionSpeed` de um anúncio; dias esperados vezes custo diário do abrigo dá a lacuna de custo; doadores apadrinham animais ordenados por lacuna. Decisões novas de arquitetura viram ADR antes do código.

- `src/petfund/need.py`: probabilidades das 5 faixas → dias esperados → lacuna. Único lugar onde moram os dias por faixa; a faixa 4 é censurada e entra como 100 dias. Custo diário é sempre argumento, nunca constante.
- `src/petfund/validation.py`: divisão em folds agrupada por `RescuerID` e log loss. Toda validação usa essa divisão; divisão por linha vaza o padrão do resgatador.
- `scripts/baseline.py`: piso que qualquer modelo tem de bater. Medido em 2026-12-26, 5 folds: log loss 1,4623 (frequência por tipo de animal) contra 1,6094 do uniforme; erro médio de 35,2 dias.
- `src/petfund/model.py`: regressão logística multinomial em numpy/scipy. O modelo inteiro é o dicionário descrito em `docs/model-json.md`, que é o contrato com o site: mudar entrada, fonte derivada ou transformação exige mudar esse doc, `model.py` e `web/predict.js` juntos.
- `scripts/train.py`: validação cruzada por resgatador; com `--export web` treina em tudo e grava `web/model.json` e `web/fixtures/parity.json` (anúncios sintéticos, nunca linha real). Medido em 2026-12-26: log loss 1,3716 (l2 = 0,001, escolhido na própria validação cruzada, logo levemente otimista), erro médio de 31,5 dias, P(faixa 4) calibrada por decil.
- `web/`: site estático sem build; `predict.js` refaz a previsão no navegador e `node --test web/` confere a paridade com o Python a 1e-9.
- `notebooks/petfinder-cost-gap.ipynb`: **arquivo gerado**, nunca editar à mão. `scripts/build_notebook.py` monta as células a partir de `src/petfund/*.py`, `scripts/baseline.py` e `scripts/train.py` (tira os imports `from petfund` e o bloco `__main__`) mais o texto em inglês que está no próprio script. Mudou código ou narrativa: regerar. Por isso esses arquivos precisam continuar concatenáveis num único namespace (sem nomes em conflito).
- `scripts/experiment_trees.py`: comparação com árvores (único uso de `scikit-learn`). Empatou com o logístico; números no ADR-001. Não é parte do produto.
- `scripts/export_labels.py`: grava `web/labels.json` (raça, cor, estado) a partir dos CSVs de rótulos em `data/`.
- Hospedagem (ADR-002): GitHub Pages publica `web/` a cada push em `main`, depois de `node --test web/`. Todo push em `main` vai ao ar; trabalho em andamento fica em branch.
- `notebooks/kernel-metadata.json`: destino do `kaggle kernels push -p notebooks`. O notebook roda no Kaggle e está privado; torná-lo público é ação do Vinicius.
- `docs/writeup.md`: rascunho do writeup. `docs/video-script.md`: roteiro do vídeo. Ainda não existe: vídeo gravado.

## Comandos

```bash
python -m pytest                          # todos os testes
python -m pytest tests/test_need.py -k gap  # um teste
PYTHONPATH=src python scripts/baseline.py   # piso de validação (PowerShell: $env:PYTHONPATH='src')
PYTHONPATH=src python scripts/train.py      # validação cruzada do modelo (~20 s)
PYTHONPATH=src python scripts/train.py --export web   # regrava modelo e fixtures do site
node --test web/                            # testes do site, inclui paridade Python x JS
python scripts/build_notebook.py --run      # regera o notebook, executa as células e confere com web/model.json (~40 s)
python scripts/export_labels.py             # regrava web/labels.json
```

Há dois Pythons: o `.venv` do `uv sync` (tem `scikit-learn`, não precisa de `PYTHONPATH`; usar `.venv/Scripts/python`) e o do sistema (tem `nbformat`, necessário para `build_notebook.py`). Os testes passam nos dois.

Lógica nova entra com teste falhando primeiro.

## Restrições que mudam o trabalho

- **Nunca raspar nem consultar o site ou app do PetFinder.my** (nem via browser, nem via fetch, nem dentro da demo). Só os datasets históricos do Kaggle. Violação desclassifica.
- Dados da competição são de uso não comercial e não podem ser repassados: ficam em `data/`, fora do git, e não vão para repositório público nem para serviço de terceiros que os redistribua.
- Notebook e writeup ficam públicos após o prazo: nenhuma chave ou senha neles. A demo precisa de limite de gasto em qualquer API paga.
- Todo código precisa poder sair em Apache 2.0 ou MIT (condição para o vencedor): não usar dependência ou modelo com licença incompatível.
- O writeup tem de declarar o que é simulado. Não apresentar doação, doador ou métrica de arrecadação simulados como reais, em lugar nenhum da demo.
- Envio no Kaggle, publicação de notebook, vídeo e repositório público são sempre ação do Vinicius ou com OK explícito dele.

## Critério de nota (orienta prioridade)

Ciência de dados e modelo 30%; impacto e viabilidade 30%; função e experiência 20%; custo e margem 10%; writeup e vídeo 10%. O vídeo de até 3 min é a triagem para o top 100. Há prêmios de categoria acumuláveis (Budget Deployment, Community Engagement, Premium Feature).

## Dados

Os arquivos da competição incluem o dataset histórico `petfinder-adoption-prediction/` (anúncios com `AdoptionSpeed`, fotos, rótulos de raça, cor e estado). Listar e baixar:

```bash
kaggle competitions files petfinder-ai-fur-good
kaggle competitions download petfinder-ai-fur-good -f <caminho/arquivo> -p data/
```

A listagem é paginada e dominada por imagens; baixar por arquivo, não o zip inteiro, até saber o que o produto usa.

## Ambiente

Windows 11, PowerShell como shell principal. Python 3.13 com `uv`; Node 24. Instalação de pacotes é feita pelo Vinicius (`uv sync`, `npm install`): deixar o manifesto pronto e pedir que ele rode.
