# PRD — PERSONAL EXECUTION OS

## FASES 1, 2 E 3

---

# 📌 VISÃO DO PRODUTO

## Nome do Produto
**MissionOS**

## Categoria
Sistema operacional pessoal de produtividade e execução para TDAH.

---

# 🎯 OBJETIVO PRINCIPAL

Criar um sistema de execução pessoal baseado em:
- Deep Work
- hábitos
- disciplina operacional
- foco
- rastreamento comportamental

Com foco em:
- TDAH
- consistência
- produtividade sustentável
- crescimento profissional em Engenharia de Dados.

---

# 👤 USUÁRIO-ALVO

Perfil:
- profissional com TDAH
- dificuldade de consistência
- excesso de distrações
- busca alta performance sustentável
- rotina intensa com trabalho + estudo + família

---

# PRINCÍPIOS DO PRODUTO

| Princípio | Objetivo |
|---|---|
| Baixa fricção | reduzir abandono |
| Execução rápida | minimizar procrastinação |
| Feedback visual | aumentar dopamina funcional |
| Poucas decisões | reduzir fadiga mental |
| Mobile-first | uso diário real |
| Gamificação saudável | incentivar consistência |

---

# STACK TECNOLÓGICA

| Camada | Tecnologia |
|---|---|
| Frontend | Streamlit |
| Banco local | SQLite |
| Visualização | Plotly |
| Deploy | Render |
| ORM | SQLAlchemy (futuro) |
| Persistência inicial | SQLite |

---

# FASE 1 — CORE OPERACIONAL

# 🎯 OBJETIVO
Construir o núcleo funcional do sistema.

---

# FUNCIONALIDADES

## 1️⃣ MISSÕES

### Descrição
Usuário cria missões diárias e semanais.

### Campos

| Campo | Tipo |
|---|---|
| id | inteiro |
| titulo | texto |
| categoria | texto |
| pontos | inteiro |
| status | boolean |
| data_criacao | datetime |
| data_conclusao | datetime |

---

## 2️⃣ HÁBITOS NÃO NEGOCIÁVEIS

### Hábitos padrão
- acordar 4h
- exercício
- deep work
- sem redes até 11h
- revisão noturna

---

## 3️⃣ SISTEMA DE STREAKS

### Objetivo
Mostrar sequência de dias consistentes.

### Regra
- concluiu hábito → streak +1
- falhou → reset

---

## 4️⃣ POMODORO EMBUTIDO

### Recursos
- timer 25/5
- contador diário
- histórico sessões

### Dados

| Campo | Tipo |
|---|---|
| sessao_id | inteiro |
| duracao | inteiro |
| categoria | texto |
| data | datetime |

---

## 5️⃣ RANKING OPERACIONAL

### Objetivo
Gamificação funcional.

### Níveis

| Pontos | Nível |
|---|---|
| 0–20 | Sobrevivência |
| 21–40 | Soldado |
| 41–60 | Operador |
| 61–80 | Elite |
| 80+ | Operação Brutal |

---

# FLUXO DO USUÁRIO — FASE 1

```text
Login
 ↓
Painel diário
 ↓
Criar missão
 ↓
Executar pomodoro
 ↓
Marcar hábito
 ↓
Concluir missão
 ↓
Atualizar ranking