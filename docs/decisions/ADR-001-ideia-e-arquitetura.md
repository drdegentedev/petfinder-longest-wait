# ADR-001: Apadrinhamento por lacuna de custo prevista, com inferência no navegador

Status: PROPOSED (2026-12-26)

## Contexto

A competição pede um sistema digital de arrecadação em que ciência de dados faça trabalho real (30% da nota), com custo mensal baixo (10%, mais o prêmio Budget Deployment) e demo no ar que aceite entrada nova. O único rótulo disponível nos dados é `AdoptionSpeed` (5 faixas) em cerca de 15 mil anúncios históricos. Não há dado de doador nem de doação. Consultar o site do PetFinder.my é proibido.

## Decisão

1. **Produto**: o modelo prevê a distribuição de tempo até a adoção de um anúncio. Dias esperados vezes custo diário de manutenção dá a lacuna de custo do animal. Doadores apadrinham animais ordenados por lacuna; o resgatador vê o diagnóstico do próprio anúncio.
2. **Modelo**: classificador de 5 faixas com probabilidades calibradas, só com colunas que o resgatador informa ao anunciar. Validação agrupada por `RescuerID`, porque o mesmo resgatador repete padrão de anúncio e de resultado, e divisão por linha vazaria isso.
3. **Faixa 4 é censurada** (não adotado em 100 dias). Entra na conta como 100 dias, o piso observado. A lacuna é, portanto, subestimada para quem mais espera, e isso vai declarado no writeup.
4. **Custo diário é premissa informada pelo abrigo**, nunca valor embutido no código. Na demo, o valor usado aparece na tela marcado como simulado.
5. **Inferência no navegador**: o treino (Python, notebook Kaggle) exporta o modelo para um JSON estático; o site estático calcula a previsão em JavaScript. Sem servidor, sem API paga, sem LLM na versão 1.
6. **Pagamento simulado na demo**, com o caminho real descrito no writeup (link de pagamento do próprio abrigo; o sistema não custodia dinheiro).

## Porquê

- Sem servidor, o custo por 1.000 usuários é o da hospedagem estática, perto de zero, e não há chave para vazar nem gasto para limitar.
- A lógica de lacuna em código determinístico é auditável pelo júri; o modelo só fornece probabilidades.
- Sem LLM não há superfície de injeção por texto de anúncio nem custo variável.

## Alternativas consideradas

- **API Python hospedada** (FastAPI em plano gratuito): permite qualquer modelo, mas tem partida a frio, custo e ponto de falha durante o julgamento.
- **LLM para reescrever o anúncio**: bom para a nota de experiência, mas adiciona custo por uso e chave a proteger. Fica como candidato a Premium Feature, fora da versão 1.
- **Imagens (dataset de fotos)**: pode melhorar a previsão, mas exige modelo de visão no navegador ou servidor. Só entra se a versão tabular ficar fraca na validação.
- **Assistente de anúncio com gorjeta** e **recomendador para doador**: descartados na escolha da ideia (elo fraco com dinheiro; sem dado de doador).

## Medição que sustenta o item 5 (2026-12-26)

Mesmos 5 folds por resgatador, 14.993 anúncios, mesmas colunas:

- Frequência por tipo de animal (piso): log loss 1,4623.
- Regressão logística (a que vai no site): 1,3716; erro médio 31,5 dias; 57,0% de faixa 4 entre os 20% com maior P(faixa 4).
- Árvores com boosting (`scripts/experiment_trees.py`, `HistGradientBoostingClassifier`, 3 configurações): 1,3704 a 1,3769; erro médio 30,9 dias; 57,8% a 58,1%.

A melhor configuração de árvores ganha 0,0012 de log loss, menos que a variação entre folds (1,360 a 1,390 no logístico). Não paga a perda de um modelo que cabe em JSON e roda no navegador. Ganho adicional, se vier, vem de informação nova, não de outro algoritmo nas mesmas colunas.

Palavras da descrição (sondagem descartável, TF-IDF de 300 e de 2.000 termos somado às mesmas entradas, `LogisticRegression` do scikit-learn): melhor log loss 1,3664 contra 1,3719 sem texto na mesma sondagem; 58,6% contra 57,0% no ranqueamento. Ganho de 0,005 não justifica levar vocabulário e tokenização idênticos para o navegador. Texto fica fora; a informação que resta testar são as fotos.

## Consequências

- A família de modelo fica restrita ao que se exporta para JSON e se avalia em JS (regressão logística, árvores).
- O texto da descrição só entra por atributos simples calculáveis no navegador.
- Reversível: trocar para API hospedada depois exige só mover a função de previsão.
