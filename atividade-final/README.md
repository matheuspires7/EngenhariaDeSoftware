# Atividade Prática — Laboratório de Engenharia de Software
**Disciplina:** Laboratório de Engenharia de Software  
**Professor:** Prof. Juan Hassam  
**Aluno:** Matheus Di Sabatino Pires  
**Data Final:** 11 de dezembro  
**Local de Entrega:** Repositório de atividades no GitHub criado na primeira semana de aula (não subir no repositório do projeto final).

Implemente um **Motor de Descontos e Limite de Gastos** em Python (`Repository` + `Strategy`) com testes em `pytest` e commits semânticos (`feat:`, `fix:`, `test:`, `refactor:`). Partes das regras e respostas foram deixadas em branco ou incompletas de propósito.

---

## AD 1 — Modelo e Validação
Crie `src/ledger.py` com as classes `Entry` e `AccountLedger`.

- Bloqueie valores zerados ou negativos com `ValueError`.
- Limite mensal padrão: `R$ 1000,00`.
- O que acontece se uma nova despesa ultrapassar o limite mensal? **A despesa é recusada com `LimiteMensalExcedidoError` (que herda de `ValueError`) e não é salva. Se a despesa deixar o total exatamente igual ao limite, ela é aceita.**

Obs.: o `Entry` foi movido para `src/entry.py` num commit `refactor:` para evitar import circular com o `repository.py`, mas continua podendo ser importado de `src/ledger.py`.

---

## AD 2 — Padrão Strategy
Implemente duas estratégias intercambiáveis para cálculo de desconto/benefício: `NoDiscountStrategy` e `TieredCashbackStrategy`.

- Aplique a estratégia escolhida no registro da transação.
- Qual regra define o percentual quando o valor fica exatamente na faixa de transição? **A faixa é inclusiva: até R$ 100,00 (incluindo os R$ 100,00) o cashback é 1%, e acima disso é 2%. Ex.: R$ 100,00 → R$ 1,00 e R$ 100,01 → R$ 2,00. O valor é arredondado para centavos.**

---

## AD 3 — Repository e Persistência
Crie `src/repository.py` usando o padrão **Repository** (com SGBD relacional configurado, sem SQLite).

- Separe consultas e gravações da regra de negócio em `AccountLedger`.
- Caminho/nome da classe do repositório: **`src/repository.py` → `PostgresEntryRepository` (PostgreSQL 16 via Docker). Também tem a `InMemoryEntryRepository`, usada nos testes que não precisam de banco. As duas seguem a interface `EntryRepository`. O `AccountLedger` só aplica as regras e pede ao repositório para salvar, remover e somar.**

---

## AD 4 — Testes (`pytest`)
Crie `tests/test_ledger.py` cobrindo:

- Limite mensal, estorno/falha e troca de `Strategy`.
- Inclua **pelo menos `5` cenários de borda** que não estejam óbvios no enunciado.

Estorno: cancela um lançamento já registrado e libera o valor no limite do mês. Falha: uma despesa inválida ou recusada não altera o total.

Cenários de borda:
1. Valor que não é número (`"abc"`, `NaN`) gera `ValueError`.
2. Valor infinito (`Infinity`) gera `ValueError`.
3. Valor com mais de 2 casas decimais (`10.005`) é recusado, porque o banco arredondava para `10.01`.
4. Despesa de R$ 0,01 gera cashback de R$ 0,00.
5. O limite reinicia na virada do mês.
6. Limite mensal zero, negativo ou que não é número gera `ValueError` ao criar o `AccountLedger`.

---

## AD 5 — Entrega no GitHub de Atividades e Git
- Publique uma pasta dedicada (ex.: `atividade-final/`) no **repositório de atividades do GitHub criado na primeira semana de aula** (o mesmo usado nas entregas individuais da disciplina, separado do repositório do projeto final) até **11 de dezembro**.
- Use **Conventional Commits** no histórico.
- **Link da pasta da entrega da atividade:** https://github.com/matheuspires7/EngenhariaDeSoftware/tree/main/atividade-final
- **Comando para rodar os testes:** dentro de `atividade-final/` (PowerShell):
  ```powershell
  pip install -r requirements.txt
  Copy-Item .env.example .env
  docker compose up -d
  python -m pytest -v
  ```
  O PostgreSQL do Docker roda na porta `5433`, porque a 5432 já estava ocupada por um PostgreSQL instalado na máquina. Na primeira vez, espere alguns segundos depois do `docker compose up -d` para o banco terminar de subir antes de rodar os testes. Sem o banco, os testes de integração são pulados e o resto roda normal.
- **Maior bug ou dúvida resolvida por você na implementação:** Testando valores com mais de duas casas decimais, percebi que uma despesa de `10.005` ficava como 10.005 no repositório em memória, mas virava 10.01 no PostgreSQL, porque a coluna é `NUMERIC(12, 2)` e o banco arredonda sozinho. Ou seja, o mesmo código dava totais diferentes dependendo do repositório usado. Resolvi validando no próprio `Entry`: valores com mais de 2 casas são recusados com `ValueError`, então nenhum valor chega ao banco para ser arredondado. Na mesma correção, passei a converter o valor dentro do `Entry`, porque textos como `"abc"` e `"NaN"` geravam `InvalidOperation` em vez de `ValueError`.
