# Dica Clara — primeira versão do fluxo de rascunhos

Este protótipo cria uma prévia de texto e uma arte quadrada SVG para revisão. **Não publica no site, Instagram ou TikTok e não faz commit no repositório.** Esta branch de teste não contém workflow do GitHub Actions: automação, agendamento, deploy e publicação social permanecem desligados.

## Arquitetura recomendada

- **GitHub Pages:** continua servindo o site estático atual; não precisa migrar.
- **GitHub Actions:** o workflow não foi incluído nesta branch. Uma execução sob demanda e o armazenamento de artefatos exigem revisão e aprovação separadas antes de adicionar um workflow.
- **Gemini API:** revisão editorial opcional, disponível apenas ao executar o script localmente com uma chave e um modelo fornecidos no ambiente. O modelo deve ser escolhido no AI Studio entre os marcados como gratuitos naquele momento. Cotas dependem do modelo, projeto e conta e podem mudar; consulte [preços](https://ai.google.dev/gemini-api/docs/pricing) e [limites oficiais](https://ai.google.dev/gemini-api/docs/rate-limits). Não vincule cobrança nem selecione um modelo pago. Se o limite gratuito acabar, pare; não troque para cobrança.
- **Telegram Bot API:** o script opcional está no código, mas não há workflow nem configuração de envio nesta branch. Nenhuma mensagem é enviada pelo push ou por execução automática. Qualquer teste de envio dependerá de aprovação e configuração separadas.
- **Supabase/Vercel:** desnecessários para esta primeira fase. Supabase só faria sentido se fosse preciso guardar estado, fila de aprovações ou histórico estruturado; Vercel não é necessário enquanto o site estático estiver no GitHub Pages.

## O que está pronto neste protótipo

1. Seis dicas curtas de Português em `topics.json`, cada uma com fatos permitidos e link de fonte.
2. Geração local de um Markdown e de uma arte SVG 1080 × 1080.
3. Chamada opcional ao Gemini no script local; a IA pode revisar linguagem, mas não é tratada como fonte factual.
4. Script opcional de envio de texto ao Telegram, mantido como código, mas sem workflow ou configuração ativa nesta branch.
5. Nenhum workflow, agendamento, etapa de deploy, publicação ou commit automático está incluído nesta branch.

## Para testar apenas localmente

```bash
python3 scripts/draft_daily.py --topic ha-a --output-dir preview
```

Para um teste local do modelo (depois de configurar a chave e o modelo no ambiente, sem registrar os valores em arquivos):

```bash
GEMINI_API_KEY='(chave local)' GEMINI_MODEL='(modelo gratuito atual)' \
  python3 scripts/draft_daily.py --topic ha-a --output-dir preview --use-gemini
```

A chamada ao Gemini não é necessária para testar a arte. A prévia continua sempre marcada como não publicada.

## Configuração futura no GitHub — ainda não aplicada

Esta branch não contém workflow do GitHub Actions. Uma eventual inclusão ou ativação deverá ser revisada e aprovada separadamente. Se isso ocorrer, a configuração exigirá:

- Segredo `GEMINI_API_KEY`, criado pelo proprietário no AI Studio, sem ativar faturamento.
- Variável `GEMINI_MODEL` com um modelo que o AI Studio mostre no nível gratuito disponível.
- Para Telegram, opcionalmente `TELEGRAM_BOT_TOKEN` e `TELEGRAM_CHAT_ID`, de um bot dedicado ao Dica Clara. O usuário inicia esse bot uma vez para que ele possa enviar uma mensagem. Não reutilize o token do projeto A30 sem autorização renovada.

Se um workflow for aprovado e incluído futuramente, o fluxo de teste poderá permitir escolher um tópico, pedir revisão Gemini e, separadamente, optar pelo envio ao Telegram. **Nada disso está ativo nesta branch; nenhum token, chave ou chat ID está incluído nesta cópia.**

## Fontes de vagas, concursos e notícias

Canais públicos oficiais já conferidos:

- [Portal oficial do SIME de Aparecida](https://trabalho.aparecida.go.gov.br/). A Prefeitura informa que as vagas são atualizadas diariamente, mas a página consultada nesta preparação mostrou notícias e informações de atendimento, não uma listagem estruturada/API pública que possamos confirmar para integração automática.
- [Prefeitura de Aparecida — boletim de 23/11/2026](https://aparecida.go.gov.br/empresas-de-aparecida-ofertam-mais-de-2-mil-vagas-de-emprego-nesta-semana-pelo-sime). O número de vagas e funções são daquele boletim, não uma contagem ao vivo.
- [Prefeitura de Goiânia — cadastro para vagas](https://www.goiania.go.gov.br/sing_servicos/cadastro-para-vagas-de-emprego/), página municipal com instruções de atendimento e cadastro.
- [Serviço federal Buscar Emprego no SINE](https://www.gov.br/pt-br/servicos/buscar-emprego-no-sistema-nacional-de-emprego-sine). A consulta de vagas compatíveis é vinculada ao perfil cadastrado do trabalhador via Emprega Brasil/conta Gov.br; não se deve tentar coletar dados individualizados nem pedir credenciais.
- [Sead Goiás — Concursos Públicos](https://goias.gov.br/administracao/concursos-publicos/), página oficial atualizada em 06/11/2026 quando consultada; os certames listados estavam com situação “Homologado”, portanto não deve ser tratada, sem conferência adicional, como uma lista de inscrições abertas.
- [Diário Oficial do Estado de Goiás](https://diariooficial.abc.go.gov.br/), fonte primária para conferir editais, retificações e atos publicados.

**Vagas, notícias e concursos em Goiás não são coletados nem publicados automaticamente nesta versão.** Para cada item futuro, o editor precisa confirmar link oficial direto, data de publicação/atualização, município/órgão e prazo/condições quando houver. O Gemini poderá resumir os fatos fornecidos, mas não pode inventar nem validar disponibilidade. A busca diária de vagas/notícias exige uma fonte pública estruturada documentada ou uma etapa de curadoria humana.

## Antes de ligar a rotina diária

1. Revisar as seis dicas e as respectivas fontes.
2. Testar a geração local, com Gemini apenas se configurado; qualquer teste de envio ao Telegram depende de aprovação separada.
3. Expandir a fila editorial para reduzir repetição e definir uma fonte estruturada ou uma etapa de curadoria para vagas/notícias.
4. Só então pedir aprovação para ligar a geração diária de rascunhos. Mesmo após isso, publicação pública permanece sempre manual, até uma aprovação separada.
