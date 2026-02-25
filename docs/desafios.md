# 🧩 Desafios — Simulador de Ecossistema (Avançado)

Esta lista é pensada para:
- melhorar o projeto tecnicamente
- aumentar a profundidade do aprendizado

---

## 🟢 Nível 1 — Ajustes controlados

### 1) Criar “modo silencioso”
Hoje o jogo imprime bastante coisa.
Crie um modo onde:
- só aparece o status a cada 7 dias
- o log continua registrando tudo

Objetivo:
- controle de output
- organização do loop

---

### 2) Adicionar “taxa de mortalidade natural”
Mesmo com comida, animais podem morrer.
Implemente:
- herb: 1% por dia
- pred: 2% por dia

Objetivo:
- modelagem realista
- pequenas mudanças por passo

---

## 🟡 Nível 2 — Métricas e análise

### 3) Exportar log em CSV (sem bibliotecas externas)
Crie um arquivo `log.csv` com colunas:
- dia, estacao, plantas, agua, herb, pred, fertilidade, doenca_herb, doenca_pred

Objetivo:
- arquivo e persistência
- dados para análise (Excel/Sheets)

---

### 4) Adicionar “índice de equilíbrio”
Crie um número (0 a 100) que mede estabilidade.

Exemplo:
- plantas não podem estar quase 0 nem quase 1000
- herb e pred não podem estar 0
- variações bruscas reduzem a nota

Objetivo:
- matemática aplicada
- leitura do comportamento do sistema

---

## 🔵 Nível 3 — Eventos avançados

### 5) Evento “incêndio”
Probabilidade baixa (ex: 3% no verão):
- plantas diminuem bastante
- fertilidade cai
- herbívoros podem morrer

Objetivo:
- eventos raros
- múltiplas variáveis afetadas

---

### 6) Evento “invasão de espécie”
Introduza uma nova espécie:
- “gafanhotos”: comem plantas e competem com herbívoros
OU
- “raposa”: caça herbívoros (novo predador)

Objetivo:
- expansão do estado
- regras novas, mantendo coerência

---

## 🟣 Nível 4 — Arquitetura de código (bem avançado)

### 7) Separar o projeto em módulos
Criar arquivos:
- `model.py` (regras)
- `ui.py` (interface)
- `main.py` (loop)

Objetivo:
- arquitetura de projeto
- escalabilidade

---

### 8) Rodar múltiplas simulações (experimentos)
Peça:
- rodar 20 simulações com o mesmo número de dias
- medir quantas terminam em colapso
- calcular taxa de colapso (%)

Objetivo:
- pensamento científico
- repetição e estatística simples

---

## 🐾 Missão Especial da Hikaru Cientista

> “Faça uma hipótese antes de rodar!”

Exemplos:
- “Se eu aumentar predadores, herbívoros vão cair e plantas vão subir.”
- “Se chover muito na primavera, plantas explodem e herbívoros também.”
- “Se vacinar no inverno, eu evito colapso.”

Depois:
- rode a simulação
- compare com o log
- escreva 3 linhas: o que aconteceu e por quê

---

## ✅ Checklist de Portfólio Docente

Para deixar o projeto forte no GitHub:

- [ ] README com prints (imagens em assets)
- [ ] docs explicando regras (este arquivo + regras_do_modelo.md)
- [ ] log exportável (CSV)
- [ ] 2 modos (automático e interativo)
- [ ] 3 desafios implementados (mostra evolução real)

---

Se você implementar 1 ou 2 desafios, este projeto já vira um exemplo excelente de:
**programação + ciências naturais + pensamento sistêmico**.