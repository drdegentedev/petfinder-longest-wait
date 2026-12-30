# ADR-002: Demo no GitHub Pages, publicada a partir de `web/` do repositório público

Status: ACCEPTED (2026-12-30). Com OK do Vinicius no mesmo dia, o repositório ficou público em https://github.com/drdegentedev/petfinder-longest-wait e o Pages serve a demo em https://drdegentedev.github.io/petfinder-longest-wait/ (primeira publicação conferida arquivo a arquivo; `model.json` servido idêntico ao local).

## Contexto

A entrega exige demo no ar até o fim do julgamento (resultado previsto para 30/04/2027) e repositório GitHub público quando há código fora do notebook, que é o caso. O ADR-001 já fixou site estático sem servidor. `web/` tem 52 KB nos arquivos que o navegador carrega (medido em 2026-12-30, sem compressão) e não tem etapa de build. O custo mensal entra em 10% da nota e no prêmio Budget Deployment.

## Decisão

1. Hospedar no **GitHub Pages**, a partir do mesmo repositório público que a entrega já exige.
2. Publicar só a pasta `web/`, por um workflow de GitHub Actions (`actions/upload-pages-artifact` apontando para `web/`), disparado por push em `main`. Antes de publicar, o workflow roda `node --test web/`: paridade quebrada não vai ao ar.
3. Sem domínio próprio. O endereço `*.github.io` basta e não tem custo nem renovação que vença durante o julgamento.
4. Retenção: o Pages guarda só a última publicação; os artefatos de build do Actions expiram pelo padrão do GitHub. Nada a podar à mão.

## Porquê

- Um serviço a menos: o repositório público é obrigatório de qualquer forma, então a hospedagem não cria conta, chave nem painel novos.
- Custo zero em dinheiro e nenhuma API paga, logo não há gasto a limitar.
- O site inteiro cabe em uma requisição pequena; o limite de tráfego do Pages (100 GB por mês, valor de memória, não reconferido na documentação) daria da ordem de 1,9 milhão de carregamentos completos de 52 KB por mês.
- Reversível (decisão tipo 2): os arquivos são estáticos e sem caminho absoluto; mudar de hospedagem é copiar a pasta.

## Alternativas consideradas

- **Cloudflare Pages**: também gratuito, sem teto de tráfego declarado e aceita repositório privado. Perde por exigir segunda conta e segundo ponto de configuração sem ganho que o tamanho do site justifique. É o plano B se o Pages falhar.
- **Netlify ou Vercel**: equivalentes para site estático, com cota gratuita menor e a mesma conta extra.
- **Servir da raiz ou de `/docs` sem Actions**: dispensaria o workflow, mas obrigaria a mover `web/` ou a duplicar os arquivos.

## Pendências que dependem do Vinicius

1. **`web/labels.json` em repositório público.** O arquivo traz nomes de raça, cor e estado copiados dos CSVs de rótulos da competição, e a regra proíbe repassar dados da competição. São tabelas de códigos, não anúncios, e `web/model.json` só tem coeficientes; ainda assim a leitura da regra é dele. Se a resposta for não, o formulário passa a pedir código numérico ou a usar uma lista própria de nomes, e isso muda `choices.js`.
2. **Histórico do git.** Conferido em 2026-12-30 nos 4 commits de `main` (34 caminhos): nenhum arquivo de `data/`, CSV ou segredo. Reconferir no dia de abrir o repositório.
3. Resolvida: OK dado em 2026-12-30. A pendência 1 foi publicada junto, sem resposta explícita sobre `labels.json`; se a leitura da regra for não, tirar o arquivo e reescrever o histórico.

Licença: MIT, arquivo `LICENSE` na raiz, a mesma já declarada no `pyproject.toml`.

## Consequências

- Todo push em `main` vira publicação; trabalho em andamento vai em branch.
- O Pages não permite cabeçalhos HTTP próprios. A política de conteúdo já está em `<meta>` no `index.html`, então nada se perde.
- `web/fixtures/` e os arquivos de teste ficam acessíveis por URL. São sintéticos e já estariam no repositório público.
