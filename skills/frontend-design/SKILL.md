---
name: frontend-design
description: "Desenha e entrega interface de produto com hierarquia, estados completos, acessibilidade e verificação no navegador."
version: 1.0.0
author: Vinicius Costa
license: MIT
metadata:
  tags: "frontend, design, ui, accessibility, responsive"
  related_skills: "hardmode, software-design, cli-design"
---

# Frontend Design

Esta skill decide a tela: hierarquia, estados, acessibilidade e acabamento. O motor de processo é o `hardmode`; siga o checklist dele e use o workflow `visual-parity` apenas quando a meta for igualdade pixel a pixel com uma baseline existente. Design de terminal fica em `cli-design`.

## Quando usar

- Tela nova, redesenho ou refatoração visual de produto web.
- Interface que funciona mas não tem hierarquia, estado ou acessibilidade.
- Entrega de landing, dashboard, formulário, onboarding, estado vazio.
- Crítica vaga ("está feio", "não parece profissional") que precisa virar decisão verificável.

Não use para igualar pixel de tela existente, para CLI, nem para escolher biblioteca de componentes sem decisão visual.

## Regras duras

1. **A tela tem um trabalho principal, escrito em uma frase, antes do primeiro pixel.** "O usuário encontra o pedido atrasado e pede reembolso em dois cliques". Se a frase precisa de "e" para caber, são duas telas.
2. **Hierarquia antes de decoração.** O olho precisa saber onde começar, o que é secundário e qual é a ação. Se tudo pesa igual, nada pesa.
3. **Todo estado existe.** Vazio, carregando, erro, parcial, sucesso, sem permissão, offline quando aplicável. Estado ausente é bug, não fase 2.
4. **Conteúdo real.** Texto e dado plausíveis na entrega. Lorem ipsum só em protótipo descartável que será jogado fora.
5. **Acessibilidade entra na construção, não no final.** Contraste, foco visível, alvo de toque, rótulo, ordem de tabulação e leitor de tela são critério de aceite.
6. **Responsivo é decisão de conteúdo.** Defina o que some, o que reordena e o que vira scroll. Encolher tudo até caber não é responsivo.
7. **Movimento tem orçamento e motivo.** Cada animação responde a uma pergunta do usuário e respeita `prefers-reduced-motion`.
8. **Aprovação exige evidência visual.** Screenshot em pelo menos 3 larguras, teclado testado, estados capturados. Descrição não aprova tela.

## Procedimento

1. **Brief.** Preencha `templates/design-brief.md` antes de abrir o editor. Trabalho principal, usuário, conteúdo disponível, restrições e critério de pronto. Brief de uma página; brief de dez é desculpa para não decidir.
2. **Referências e inventário.** Abra 3 a 5 telas reais do mesmo domínio e diga o que cada uma resolve. Liste o conteúdo que existe de verdade: títulos, números, nomes, mensagens de erro. Faltando dado, escreva o dado fictício plausível no brief e marque como fictício.
3. **Duas ou três direções.** Produza 2 ou 3 propostas visuais completas, cada uma com uma tese em uma frase ("densa e operacional", "calma e editorial", "rápida e orientada a teclado"). Cada direção cobre a mesma tela e o mesmo conteúdo.
4. **Escolha olhando.** Renderize as direções e mostre screenshot lado a lado. O usuário decide pela imagem, não pela descrição. Registre a escolha e o motivo em uma linha no brief.
5. **Construção.** Monte com o design system existente primeiro. Componente novo só quando o existente não cobre o caso, e então nasce como primitivo reutilizável, não como estilo local. Nomeie a ação primária no código (`PrimaryAction`), não `ButtonBlue`.
6. **Estados.** Implemente a tabela de estados antes de refinar acabamento. Cada estado é uma rota, query ou mock que você consegue abrir sozinho.
7. **Responsivo.** Escolha os breakpoints pelo conteúdo, não por aparelho. Escreva no brief o que some, o que reordena e o que vira scroll em cada faixa.
8. **Acessibilidade.** Passe o checklist durante a construção. Corrija contraste e foco na hora; não acumule para o fim.
9. **Verificação.** Rode a página e siga a seção de verificação abaixo. Sem screenshot e teste de teclado, a entrega é `NÃO VERIFICADO`.

## Hierarquia e layout

- Uma ação primária por tela. Secundária é botão fantasma ou link; nunca dois botões sólidos competindo.
- Três níveis no máximo: título, corpo, meta. Um quarto nível é sinal de conteúdo mal cortado.
- Proximidade manda mais que linha: espaço entre grupos maior que espaço dentro do grupo.
- Uma coluna de referência por bloco. Alinhamento à esquerda para texto; centralizar só o que é curto e simétrico.
- Grid de 12 colunas no desktop e 4 no mobile. Conteúdo de leitura entre 60 e 75 caracteres por linha.
- Densidade é escolha: dashboard pode ser denso, fluxo de decisão não. Escolha e mantenha na tela inteira.
- Trabalho principal e ação cabem juntos na primeira viewport. Se a ação exige scroll, a hierarquia falhou.
- Ordem do DOM = ordem visual = ordem de tabulação. Quebrar essa igualdade quebra leitor de tela.

**Corte na primeira revisão:**
- Dashboard de cartões idênticos sem hierarquia.
- Gradiente roxo (ou qualquer cor) sem função.
- Ícone sozinho como única affordance de ação.
- Modal para fluxo que precisa de página própria.
- Texto cinza claro em fundo branco como sinônimo de elegância.

## Tipografia, cor e espaço

- Escala com 4 ou 5 tamanhos derivados de uma razão (1.2 ou 1.25). Nada de 15px, 17px, 19px por feeling.
- Duas famílias no máximo: uma para texto, uma para número ou código quando necessário.
- Corpo com 16px mínimo na web, `line-height` 1.5, linhas de 60 a 75 caracteres.
- Cor: uma de destaque, uma rampa neutra de 6 a 8 passos e tokens semânticos (`--surface`, `--text-muted`, `--danger`). Hex solto no componente é dívida.
- Contraste mínimo 4.5:1 para texto e 3:1 para texto grande, ícone e borda de controle.
- Espaço em escala de 4 ou 8. Margem de 13px é sinal de olho, não de sistema.
- Raio e sombra: no máximo dois valores, aplicados por papel (cartão, popover, modal).

## Estados obrigatórios

| Estado | O que a tela mostra | Erro comum |
| :--- | :--- | :--- |
| Vazio | por que está vazio e a ação de saída | "Nenhum resultado" sem saída |
| Carregando | skeleton com a forma do conteúdo final | spinner central em lista |
| Erro | o que falhou, o que foi preservado, tentar de novo | "Algo deu errado" |
| Parcial | o que carregou, o que faltou, recarregar | zero silencioso no lugar de lacuna |
| Sucesso | confirmação e próximo passo | toast que some sem contexto |
| Sem permissão | o que falta e quem libera | 403 genérico |
| Offline | o que ainda funciona e o que sincroniza depois | tela branca |

Carregamento acima de 300ms mostra skeleton; abaixo disso, nada pisca. Estado parcial nunca é exibido como zero: número ausente e número zero são informações diferentes.

## Copy de interface

- Botão: verbo e objeto ("Salvar alterações", "Convidar pessoa"). "OK", "Enviar" e "Continuar" só quando o contexto é inequívoco.
- Erro diz o que aconteceu e o que fazer. Sem culpar o usuário, sem humor, sem ponto de exclamação.
- Sentence case em rótulos, títulos e botões.
- Rótulo acima do campo e sempre visível. Placeholder é exemplo, não rótulo.
- Vazio não é erro: "Nenhum projeto ainda. Crie o primeiro."
- Número e data no formato do locale, com unidade explícita.
- Microcopy de destruição diz o que será perdido e oferece desfazer quando possível.

## Movimento

- Orçamento: 120 a 200ms para micro (hover, foco), 240 a 320ms para painel ou troca de tela. Acima disso, justifique.
- Movimento responde a uma pergunta: de onde veio, o que mudou, para onde vai. Sem resposta, corte.
- Easing de saída na entrada. Sem bounce, sem parallax, sem animação decorativa em loop.
- `prefers-reduced-motion: reduce` remove deslocamento e parallax, mantém fade curto.
- Percepção de velocidade vale mais que animação: skeleton estável e atualização otimista ganham de spinner bonito.

## Verificação no navegador

Rode a página real (dev server ou build), nunca uma descrição dela. Guarde o caminho de cada evidência.

1. Screenshot em 360, 768 e 1440, mais o breakpoint que a tela define. Salve em `artifacts/` ou pasta equivalente.
2. Percorra com Tab do primeiro ao último controle. Confira foco visível, ordem lógica e ausência de armadilha de foco.
3. Force cada estado por mock, query string ou devtools. Capture vazio, carregando, erro, parcial e sem permissão.
4. Teste zoom de 200% e viewport de 320px. Sem scroll horizontal e sem corte de conteúdo.
5. Rode `references/ui-checklist.md` item por item e anote o resultado.
6. Declare `APROVADO` só com screenshots e resultado de teclado anexados. Sem isso, `NÃO VERIFICADO`, conforme `hardmode`.
7. Comparação com baseline existente é `visual-parity`. Esta skill não aceita "quase igual" julgado no olho.

## Arquivos

| Arquivo | Uso |
| :--- | :--- |
| `templates/design-brief.md` | Brief de uma página: trabalho principal, conteúdo, direções, estados e pronto |
| `references/ui-checklist.md` | 24 itens verificáveis de hierarquia, estados, acessibilidade e responsivo |
