# Contrato do `web/model.json`

Único ponto de contato entre o treino (Python) e o site (JavaScript). Os dois lados implementam exatamente isto; a paridade é testada com `web/fixtures/parity.json`.

## Arquivo

```json
{
  "version": 1,
  "speed_days": [0.0, 4.0, 19.0, 60.5, 100.0],
  "inputs": [
    {"kind": "numeric", "source": "Age", "transform": "log1p", "mean": 1.87, "std": 1.12},
    {"kind": "onehot", "source": "Type", "levels": [1, 2]}
  ],
  "coef": [[0.1, -0.2, 0.3], "... 5 linhas, uma por faixa"],
  "intercept": [0.0, 0.0, 0.0, 0.0, 0.0]
}
```

## Vetor de entrada

Concatenação das entradas na ordem de `inputs`:

- `numeric` contribui 1 valor: `(t(x) - mean) / std`, com `t` = `identity` ou `log1p` (ln(1+x)).
- `onehot` contribui `levels.length` valores: 1 onde `x === level`, 0 nos demais. Nível desconhecido dá tudo zero.

`x` é o valor de `source` no anúncio.

## Anúncio

Objeto com os campos crus do dataset, todos obrigatórios:

`Type, Age, Breed1, Breed2, Gender, Color1, Color2, Color3, MaturitySize, FurLength, Vaccinated, Dewormed, Sterilized, Health, Quantity, Fee, State, VideoAmt, PhotoAmt` (números) e `Name, Description` (texto, pode ser vazio).

Fontes derivadas, calculadas igual nos dois lados antes de montar o vetor:

- `DescriptionWords`: número de pedaços não vazios ao dividir `Description` por espaço em branco (Python `len(s.split())`; JS `s.trim().split(/\s+/)`, 0 se vazio).
  As duas divisões discordam em U+001C a U+001F, U+0085 e U+FEFF. Medido em 2026-12-26: 1 de 14.993 descrições do treino tem algum deles; aceito, diferença de no máximo poucas palavras.
- `HasName`: 1 se `Name` sem espaços nas pontas não é vazio, senão 0.
- `PhotoAny`: 1 se `PhotoAmt > 0`, senão 0.
- `IsFree`: 1 se `Fee === 0`, senão 0.

Fonte fora dessa lista e dos campos crus = erro.

## Saída

`logits = coef · vetor + intercept` (5 valores); `probs = softmax(logits)`; `expectedDays = Σ probs[k] * speed_days[k]`; `gap = expectedDays * dailyCost`, com `dailyCost` informado por quem usa.

## `web/fixtures/parity.json`

```json
{"cases": [{"listing": {"Type": 1, "...": "..."}, "probs": [0.1, 0.2, 0.3, 0.2, 0.2], "expected_days": 41.3}]}
```

Anúncios dos fixtures são **sintéticos**. Linha real do dataset não entra em `web/` (dados da competição não podem ser redistribuídos). Tolerância de paridade: 1e-9 absoluto.
