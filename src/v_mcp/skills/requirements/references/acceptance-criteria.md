# Critérios de aceite falsificáveis

Um critério é falsificável quando existe uma execução concreta que o reprova. O teste é uma pergunta só:

> **Como esse critério falha?**

Se a resposta exige interpretação ("quando estiver lento", "quando o usuário achar confuso"), o critério ainda não está pronto. Reescreva até a resposta ser um comando, uma medição ou uma sequência de cliques.

## As quatro peças

1. **Dado**: estado inicial que o teste consegue montar. Dataset, conta, permissão, versão. Sem isso o critério depende do ambiente de quem testa.
2. **Quando**: uma ação. Duas ações no mesmo `quando` produzem dois critérios disfarçados de um.
3. **Então**: resultado observável de fora. Texto na tela, linha no banco, código HTTP, arquivo no disco, tempo medido.
4. **Onde mede**: ambiente, dataset e método. "Em staging, p95, com o seed de 50 mil itens" vale mais que qualquer adjetivo.

## Exemplos

### 1. Desempenho

Ruim: "A listagem precisa ser rápida."

Bom: "Dado o dataset de seed com 200 mil pedidos, quando o usuário abre a listagem com filtro de status, então o p95 da resposta é ≤ 400 ms, medido em staging com o mesmo hardware de produção."

Falha quando: o p95 passa de 400 ms ou o dataset de seed não existe. Nos dois casos o teste reprova de forma objetiva.

### 2. Tratamento de erro

Ruim: "O upload deve tratar arquivos inválidos."

Bom: "Dado um CSV de 3 MB com uma linha sem a coluna `email`, quando o usuário envia o arquivo, então nada é gravado no banco e a tela mostra o número da linha com problema."

Falha quando: qualquer linha válida é gravada antes do erro, ou a mensagem não traz o número da linha.

### 3. Migração de dados

Ruim: "A migração deve preservar os dados."

Bom: "Dado o dump de produção de 12/11 com 41.302 contas, quando a migração roda duas vezes seguidas, então a contagem final é 41.302 e nenhuma conta tem `created_at` nulo."

Falha quando: a segunda execução duplica registros ou zera campos. O critério cobre idempotência porque a falha é descrita.

### 4. Permissão

Ruim: "O acesso deve ser seguro."

Bom: "Dado um usuário com papel `viewer`, quando ele chama `DELETE /projects/:id`, então a resposta é 403 e o projeto continua existindo."

Falha quando: a resposta é 200, 204 ou o registro some. Um único caso negativo já prova o controle.

### 5. Experiência de uso

Ruim: "O onboarding deve ser intuitivo."

Bom: "Dado um usuário que nunca viu o produto, quando ele recebe o link de convite, então conclui a primeira fatura em no máximo 3 telas, medido em teste com 5 participantes e sem ajuda do moderador."

Falha quando: qualquer participante precisa de uma quarta tela ou de intervenção. Ainda é medição, não opinião.

### 6. Contrato de API

Ruim: "A API deve continuar compatível."

Bom: "Dado um cliente que envia apenas os campos da v1, quando chama `POST /orders`, então recebe 201 e o payload de resposta contém `id`, `status` e `total`, sem campo removido."

Falha quando: um campo some, muda de tipo ou o status deixa de ser 201.

## Checagens antes de aceitar o critério

- Existe um teste, script ou comando que o executa? Se não, o critério é promessa.
- O resultado aparece fora do processo que o produziu? Log interno não conta como observável.
- O número tem unidade, ponto de medição e dataset? "Rápido" não tem; "p95 ≤ 300 ms em staging" tem.
- O critério reprova por um motivo só? Se dois comportamentos podem falhar juntos, separe em R1a e R1b.
- O caso negativo está coberto? Caminho feliz sozinho não prova tratamento de erro nem permissão.
- Quem assina o aceite consegue rodar a verificação sem pedir ajuda ao autor?
