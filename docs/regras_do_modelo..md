# 📐 Regras do Modelo — Simulador de Ecossistema

Este documento descreve, de forma clara, as regras usadas na simulação.
A ideia é que o aluno entenda que um ecossistema pode ser modelado como:
- **variáveis de estado** (plantas, água, populações)
- **regras de atualização** (como tudo muda a cada “dia”)
- **eventos** (seca, chuva, doença)

---

## 1) Variáveis de Estado (o “mundo”)

O simulador mantém um dicionário `estado` com:

- `dia` (int): dia atual da simulação
- `plantas` (float): biomassa vegetal (0 a 1000)
- `agua` (int): recurso hídrico (0 a 500)
- `herb` (int): população de herbívoros (coelhos)
- `pred` (int): população de predadores (lobos)
- `fertilidade` (float): acelera ou desacelera o crescimento das plantas (0.2 a 2.0)
- `doenca_herb` (int): nível de doença nos herbívoros (0 a 100)
- `doenca_pred` (int): nível de doença nos predadores (0 a 100)
- `log` (lista): histórico resumido por dia

---

## 2) Tempo e Estações

- O tempo passa em **dias**
- Cada estação dura **30 dias**
- O ciclo completo tem 120 dias:
  - Primavera (dias 1–30)
  - Verão (31–60)
  - Outono (61–90)
  - Inverno (91–120)
- Depois reinicia.

A estação influencia:
- ganho/perda de água
- bônus/penalidade de crescimento
- chance de eventos extremos (seca/chuva)
- chance de surtos (doenças)

---

## 3) Clima e Água

A cada dia, o clima altera a água:

- **Primavera**: tende a aumentar água
- **Verão**: tende a perder água (evaporação)
- **Outono**: intermediário
- **Inverno**: tende a perder um pouco

### Eventos extremos
- **Seca (mais provável no verão)**:
  - reduz água
  - reduz fertilidade
- **Chuva forte (mais provável na primavera)**:
  - aumenta água
  - aumenta fertilidade

---

## 4) Crescimento das Plantas (biomassa)

As plantas crescem com base em 3 ideias:

### (A) Quanto mais água, maior o crescimento
Existe um **fator_agua** calculado a partir de `agua`.
Se a água é baixa, as plantas quase não crescem.

### (B) Fertilidade acelera o crescimento
Se `fertilidade` sobe, plantas crescem mais rápido.
Seca pode derrubar a fertilidade.

### (C) Capacidade máxima (carrying capacity)
O máximo de plantas é **1000**.

Quanto mais perto de 1000, menor o crescimento.
Isso evita “plantas infinitas” e imita limites naturais.

Resumo:
- plantas aumentam por dia
- mas o crescimento diminui perto do limite máximo

---

## 5) Herbívoros (coelhos): comer, sobreviver, reproduzir

Herbívoros precisam de plantas:

- Cada herbívoro consome ~4.5 de plantas por dia
- Se houver plantas suficientes:
  - plantas diminuem
  - herbívoros podem reproduzir (crescer um pouco)
- Se não houver plantas suficientes:
  - plantas vão para 0
  - herbívoros morrem por fome

### Reprodução dos herbívoros
A reprodução depende de:
- taxa base (crescimento natural)
- água (ambiente melhor/pior)
- doença (reduz reprodução e causa mortes)

---

## 6) Predadores (lobos): caçar, sobreviver, reproduzir

Predadores dependem de herbívoros:

- Se não houver herbívoros:
  - predadores morrem por fome
- Se houver:
  - predadores caçam uma quantidade calculada (depende da abundância de presas)
  - herbívoros diminuem
  - predadores podem reproduzir se “comeram o suficiente”
  - se caçaram pouco, predadores podem morrer por fome parcial

### Ideia central
Predadores controlam herbívoros,
e herbívoros controlam plantas.
Isso cria ciclos.

---

## 7) Doenças: surtos e recuperação

Há dois níveis:
- `doenca_herb`
- `doenca_pred`

Doença pode:
- surgir em qualquer estação (mais provável no inverno)
- piorar com superpopulação
- causar mortes
- reduzir reprodução (indiretamente, pelo “penal_doenca”)

Também existe recuperação natural:
- o nível pode diminuir aleatoriamente com o tempo

---

## 8) Intervenções do Usuário (modo interativo)

O usuário pode alterar o ecossistema durante a simulação:

1) Irrigar: aumenta água
2) Reflorestar: aumenta plantas
3) Introduzir herbívoros: aumenta coelhos
4) Introduzir predadores: aumenta lobos
5) Vacinar: reduz doença (herb/pred/ambos)

### Objetivo pedagógico
Mostrar que:
- mudanças pequenas podem estabilizar ou causar colapso
- “mexer demais” pode gerar efeitos inesperados

---

## 9) Condições de Fim

A simulação termina se ocorrer:
- colapso total:
  - plantas ~ 0
  - herb = 0
  - pred = 0

Ou se o usuário encerrar manualmente (modo interativo).

---

## 10) O que observar no Log

O log registra, por dia:
- estação
- quantidade de plantas
- água
- herbívoros e predadores

Perguntas de análise:
- Em que estação o colapso acontece mais?
- O que acontece quando predadores caem muito?
- Como a água influencia as plantas e o resto do ciclo?
- A vacinação muda o destino do sistema?

---

## ✅ Nota para alunos avançados

Esse modelo é uma simplificação.
Mesmo assim ele mostra um princípio real:
**ecossistemas são sistemas dinâmicos com feedback**.

O foco aqui não é “biologia perfeita”.
É aprender a **simular** e pensar por regras.