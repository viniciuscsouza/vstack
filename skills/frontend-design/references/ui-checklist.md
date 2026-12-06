# Checklist de UI

Use durante a construção e na verificação final. Cada item é binário: passa ou falha. Falha vira tarefa, não observação. Aprovação sem evidência é `NÃO VERIFICADO`.

## Hierarquia

| # | Item | Passa quando |
| :--- | :--- | :--- |
| 1 | Trabalho principal em uma frase | A frase existe no brief e não precisa de "e" estrutural |
| 2 | Uma única ação primária | Só um botão sólido ou preenchido compete na tela |
| 3 | Ação primária sem scroll | Em 360 e 1440, ela aparece junto do conteúdo que age |
| 4 | Três níveis de hierarquia | Título, corpo e meta; nenhum quarto tamanho em uso |
| 5 | Proximidade correta | Espaço entre grupos maior que o espaço dentro do grupo |
| 6 | Ordem visual = DOM | Caminhada com Tab segue a mesma sequência que o olho |

## Estados

| # | Item | Passa quando |
| :--- | :--- | :--- |
| 7 | Vazio | Explica por que está vazio e oferece a ação de saída |
| 8 | Carregando | Skeleton com a forma do conteúdo, sem salto de layout |
| 9 | Erro | Diz o que falhou, preserva o dado e oferece tentar de novo |
| 10 | Parcial | Lacuna marcada como ausente; nunca exibida como zero |
| 11 | Sem permissão | Diz o que falta e quem libera o acesso |
| 12 | Sucesso | Confirma o resultado e aponta o próximo passo |
| 13 | Offline, quando aplicável | Mostra o que ainda funciona e o que sincroniza depois |

## Acessibilidade

| # | Item | Passa quando |
| :--- | :--- | :--- |
| 14 | Contraste de texto | 4.5:1 no corpo; 3:1 em texto grande, ícone e borda de controle |
| 15 | Foco visível | Todo interativo tem anel de no mínimo 2px, com 3:1 contra o fundo |
| 16 | Alvo de toque | 44x44px, ou 24x24px com espaçamento que evita erro de toque |
| 17 | Rótulo de campo | Label associado de verdade; placeholder não serve de rótulo |
| 18 | Nome acessível | Botão de ícone tem nome; imagem decorativa tem `alt=""` |
| 19 | Teclado | Tab em ordem lógica, sem armadilha, Esc fecha overlay e devolve foco |
| 20 | Zoom 200% | Sem corte, sobreposição ou scroll horizontal; texto em `rem` |

## Responsivo

| # | Item | Passa quando |
| :--- | :--- | :--- |
| 21 | Três larguras | 360, 768 e 1440 sem scroll horizontal não intencional |
| 22 | Corte declarado | O que some no mobile está escrito no brief, não escondido |
| 23 | Conteúdo denso | Tabela ou lista tem estratégia declarada: scroll, colunas ou cartão |
| 24 | Linha de leitura | Texto entre 45 e 75 caracteres por linha em telas largas |

## Como verificar

- Contraste: devtools ou axe, com o valor anotado. Não confie no olho.
- Teclado: percorra a tela inteira com Tab e Shift+Tab. Anote onde o foco some.
- Estados: abra cada um por rota, query ou mock. Se não abre sozinho, não existe.
- Larguras: 320, 360, 768, 1440 e o breakpoint que a tela define.
- Evidência: salve screenshots e o resultado do teste de teclado junto da entrega.

## Registro

| Item | Resultado | Evidência |
| :--- | :--- | :--- |
| 1 |  |  |
| 2 |  |  |
| 3 |  |  |

Falhou item de acessibilidade ou estado: corrija antes de mostrar a tela. O resto pode virar rodada seguinte, com registro.
