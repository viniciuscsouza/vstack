# Design brief

Preencha antes de abrir o editor. Uma página. Se não couber, o escopo está grande demais.

## Trabalho principal

> Em uma frase: quem faz o quê, e o que muda no fim.
- Frase:
- Ação primária da tela:
- O que o usuário faz hoje no lugar disso:

## Usuário e contexto

- Quem usa (papel, frequência, familiaridade com o domínio):
- Dispositivo provável (desktop, mobile, ambos):
- Contexto de uso (com pressa, em pé, com dados sensíveis na tela):
- O que ele já sabe ao chegar:

## Conteúdo real

Liste o conteúdo que existe de verdade. Dado inventado entra marcado como fictício.

| Bloco | Conteúdo real | Volume típico | Observação |
| :--- | :--- | :--- | :--- |
|  |  |  |  |

- Textos definitivos (títulos, botões, erros):
- Números e formatos (moeda, data, unidade):
- O que não existe e precisa ser criado:

## Restrições

- Stack e componentes disponíveis:
- Marca (cores, tipografia, logo, tom de voz):
- Prazo e o que fica fora:
- Plataformas e navegadores alvo:
- Requisito de acessibilidade além do padrão (WCAG AA é o piso):

## Direções

Duas ou três propostas completas, mesma tela e mesmo conteúdo.

| # | Nome | Tese em uma frase | Risco |
| :--- | :--- | :--- | :--- |
| A |  |  |  |
| B |  |  |  |
| C |  |  |  |

- Escolhida:
- Motivo em uma linha:
- O que da direção perdedora vale aproveitar:

## Estados

| Estado | Existe? | Como forçar | O que mostra |
| :--- | :--- | :--- | :--- |
| Vazio |  |  |  |
| Carregando |  |  |  |
| Erro |  |  |  |
| Parcial |  |  |  |
| Sucesso |  |  |  |
| Sem permissão |  |  |  |
| Offline |  |  |  |

## Responsivo

| Faixa | O que muda | O que some | O que vira scroll |
| :--- | :--- | :--- | :--- |
| 360 |  |  |  |
| 768 |  |  |  |
| 1440 |  |  |  |

## Critério de pronto

- [ ] Trabalho principal visível sem scroll na primeira viewport
- [ ] Todos os estados abrem por rota, query ou mock
- [ ] Screenshots em 360, 768 e 1440 salvos
- [ ] Teclado percorre a tela em ordem lógica, com foco visível
- [ ] Checklist de `references/ui-checklist.md` respondido
- [ ] Nenhum conteúdo fictício sem marcação
