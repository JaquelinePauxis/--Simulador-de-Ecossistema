"""
Simulador de Ecossistema (avançado) — Console
Conceitos:
- while (loop de simulação)
- variáveis de estado (populações, recursos, clima, tempo)
- regras e eventos (seca, chuva, doença)
- decisões do usuário (intervenções)
"""

import random

# =========================
# Utilidades de interface
# =========================

def limpar():
    print("\n" * 25)

def titulo(txt):
    print("=" * 70)
    print(txt)
    print("=" * 70)

def pausar():
    input("\n(Enter para continuar) ")

def pedir_int(msg, minimo=None, maximo=None):
    while True:
        s = input(msg).strip()
        if s.isdigit():
            n = int(s)
            if minimo is not None and n < minimo:
                print(f"Digite um número >= {minimo}.")
                continue
            if maximo is not None and n > maximo:
                print(f"Digite um número <= {maximo}.")
                continue
            return n
        print("Digite um número inteiro válido.")

def pedir_opcao(msg, opcoes):
    opcoes = [str(o).lower() for o in opcoes]
    while True:
        r = input(msg).strip().lower()
        if r in opcoes:
            return r
        print(f"Opção inválida. Use: {', '.join(opcoes)}")


# =========================
# Modelo do Ecossistema
# =========================

SEASONS = ["Primavera", "Verão", "Outono", "Inverno"]

def season_by_day(day):
    # 30 dias por estação -> ciclo de 120 dias
    idx = ((day - 1) // 30) % 4
    return SEASONS[idx]

def clamp(x, lo, hi):
    return max(lo, min(hi, x))

def chance(p):
    """Retorna True com probabilidade p (0.0 a 1.0)."""
    return random.random() < p

def round_int(x):
    return int(round(x))


def criar_estado_inicial():
    """
    Estado do mundo:
    - plantas: biomassa/energia do ecossistema (0..1000)
    - agua: recurso (0..500)
    - herb: população de herbívoros
    - pred: população de predadores
    - fertilidade: quão rápido plantas crescem (0.2..2.0)
    - doenca_*: nível (0..100) afetando mortalidade e reprodução
    """
    return {
        "dia": 1,
        "plantas": 320,     # biomassa total
        "agua": 180,        # recurso
        "herb": 28,         # coelhos (herbívoros)
        "pred": 6,          # lobos (predadores)
        "fertilidade": 1.0,
        "doenca_herb": 0,
        "doenca_pred": 0,
        "log": []
    }


# =========================
# Regras (o coração do projeto)
# =========================

def aplicar_clima(estado, season):
    """
    Ajusta água e crescimento com base na estação.
    E cria eventos raros (seca/chuva forte).
    """
    # Base de água por estação
    if season == "Primavera":
        delta_agua = random.randint(10, 25)
        bonus_crescimento = 1.15
    elif season == "Verão":
        delta_agua = random.randint(-20, 5)
        bonus_crescimento = 0.95
    elif season == "Outono":
        delta_agua = random.randint(-5, 15)
        bonus_crescimento = 1.0
    else:  # Inverno
        delta_agua = random.randint(-15, 0)
        bonus_crescimento = 0.85

    estado["agua"] = clamp(estado["agua"] + delta_agua, 0, 500)

    # Eventos extremos (mais avançado: prob depende da estação)
    eventos = []
    if season == "Verão" and chance(0.08):
        # seca
        perda = random.randint(30, 80)
        estado["agua"] = clamp(estado["agua"] - perda, 0, 500)
        estado["fertilidade"] = clamp(estado["fertilidade"] - 0.15, 0.2, 2.0)
        eventos.append(f"🌵 Seca: -{perda} água, fertilidade caiu.")

    if season == "Primavera" and chance(0.06):
        ganho = random.randint(30, 90)
        estado["agua"] = clamp(estado["agua"] + ganho, 0, 500)
        estado["fertilidade"] = clamp(estado["fertilidade"] + 0.10, 0.2, 2.0)
        eventos.append(f"🌧️ Chuva forte: +{ganho} água, fertilidade subiu.")

    return bonus_crescimento, eventos


def crescimento_plantas(estado, bonus_crescimento):
    """
    Plantas crescem com base em:
    - água disponível
    - fertilidade
    - limite de capacidade (carrying capacity)
    """
    capacidade = 1000
    plantas = estado["plantas"]
    agua = estado["agua"]
    fert = estado["fertilidade"]

    # Crescimento proporcional, mas com freio perto da capacidade
    # Quanto mais água, maior fator. Sem água -> quase não cresce.
    fator_agua = clamp(agua / 200, 0.05, 1.6)  # 0.05..1.6

    # crescimento bruto
    crescimento = 18 * fert * fator_agua * bonus_crescimento

    # freio logístico: reduz crescimento quando se aproxima da capacidade
    freio = clamp(1 - (plantas / capacidade), 0.05, 1.0)

    delta = crescimento * freio
    estado["plantas"] = clamp(plantas + delta, 0, capacidade)

    return f"🌿 Plantas +{round_int(delta)} (freio {freio:.2f}, água {fator_agua:.2f}, fert {fert:.2f})"


def consumo_e_reproducao_herbivoros(estado):
    """
    Herbívoros comem plantas.
    - Se comida suficiente: reproduzem um pouco
    - Se pouca comida: morrem por fome
    Também são afetados por doença.
    """
    herb = estado["herb"]
    plantas = estado["plantas"]

    if herb <= 0:
        estado["herb"] = 0
        return ["🐇 Herbívoros extintos."]

    # consumo total
    consumo_por_herb = 4.5  # ajuste do modelo
    consumo_total = herb * consumo_por_herb

    eventos = []

    if plantas >= consumo_total:
        # come e sobrevive
        estado["plantas"] = plantas - consumo_total

        # reprodução (depende de água um pouco, e de doença)
        taxa_base = 0.12
        penal_doenca = clamp(1 - (estado["doenca_herb"] / 120), 0.2, 1.0)
        bonus_agua = clamp(estado["agua"] / 250, 0.6, 1.2)

        nascimentos = round_int(herb * taxa_base * penal_doenca * bonus_agua)
        estado["herb"] = herb + nascimentos

        eventos.append(f"🐇 Comeram {round_int(consumo_total)} plantas e nasceram +{nascimentos} herbívoros.")
    else:
        # falta de comida -> mortes por fome
        deficit = consumo_total - plantas
        estado["plantas"] = 0

        # mortes proporcional ao déficit
        frac_deficit = clamp(deficit / max(consumo_total, 1), 0.0, 1.0)
        mortes_fome = round_int(herb * (0.25 + 0.60 * frac_deficit))
        estado["herb"] = max(0, herb - mortes_fome)

        eventos.append(f"🥀 Faltou comida! Herbívoros perderam -{mortes_fome} por fome.")

    # mortalidade por doença (sempre pode acontecer)
    if estado["doenca_herb"] > 0:
        mortes_doenca = round_int(estado["herb"] * (estado["doenca_herb"] / 400))
        estado["herb"] = max(0, estado["herb"] - mortes_doenca)
        eventos.append(f"🦠 Doença herbívoros: -{mortes_doenca}.")

    return eventos


def predacao_e_reproducao_predadores(estado):
    """
    Predadores caçam herbívoros.
    - Se herbívoros suficientes: predadores sobrevivem e podem reproduzir
    - Se poucos herbívoros: predadores morrem por fome
    Doença afeta também.
    """
    pred = estado["pred"]
    herb = estado["herb"]

    if pred <= 0:
        estado["pred"] = 0
        return ["🐺 Predadores extintos."]

    eventos = []

    # Caça: quantos herbívoros são capturados
    # Captura depende da relação pred/herb (se tem pouca presa, caça falha)
    if herb <= 0:
        # fome forte
        mortes_fome = round_int(pred * 0.45)
        estado["pred"] = max(0, pred - mortes_fome)
        eventos.append(f"🍂 Sem presas! Predadores -{mortes_fome} por fome.")
        return eventos

    # taxa de captura por predador
    # (quanto mais herb, mais fácil)
    facilidade = clamp(herb / 40, 0.3, 1.6)
    captura_por_pred = 1.2 * facilidade
    capturas = round_int(pred * captura_por_pred)

    capturas = min(capturas, herb)
    estado["herb"] = herb - capturas

    eventos.append(f"🐺 Caçaram -{capturas} herbívoros.")

    # Reprodução: se caçaram o suficiente
    # Cada predador precisa de ~1 presa (média) para manter bem
    presas_por_pred = capturas / max(pred, 1)

    if presas_por_pred >= 0.9:
        taxa_base = 0.08
        penal_doenca = clamp(1 - (estado["doenca_pred"] / 120), 0.2, 1.0)
        nascimentos = round_int(pred * taxa_base * penal_doenca)
        estado["pred"] = pred + nascimentos
        eventos.append(f"🐺 Predadores reproduziram: +{nascimentos}.")
    else:
        # fome parcial
        mortes_fome = round_int(pred * 0.18)
        estado["pred"] = max(0, pred - mortes_fome)
        eventos.append(f"🍂 Pouca caça: predadores -{mortes_fome} por fome.")

    # Doença nos predadores
    if estado["doenca_pred"] > 0:
        mortes_doenca = round_int(estado["pred"] * (estado["doenca_pred"] / 450))
        estado["pred"] = max(0, estado["pred"] - mortes_doenca)
        eventos.append(f"🦠 Doença predadores: -{mortes_doenca}.")

    return eventos


def eventos_de_doenca(estado, season):
    """
    Doença pode surgir e/ou piorar dependendo de condições (superpopulação, inverno).
    Também pode reduzir com o tempo.
    """
    eventos = []

    # Probabilidades por estação
    if season == "Inverno":
        p_surgir = 0.07
    else:
        p_surgir = 0.04

    # Risco aumenta com superpopulação de herbívoros
    risco_herb = clamp(estado["herb"] / 80, 0.0, 1.0)
    risco_pred = clamp(estado["pred"] / 20, 0.0, 1.0)

    if chance(p_surgir * (0.6 + risco_herb)):
        estado["doenca_herb"] = clamp(estado["doenca_herb"] + random.randint(8, 20), 0, 100)
        eventos.append("🦠 Surto entre herbívoros! (doença aumentou)")

    if chance(p_surgir * (0.5 + risco_pred)):
        estado["doenca_pred"] = clamp(estado["doenca_pred"] + random.randint(6, 16), 0, 100)
        eventos.append("🦠 Surto entre predadores! (doença aumentou)")

    # Recuperação natural (se não estiver em pico)
    if estado["doenca_herb"] > 0 and chance(0.55):
        estado["doenca_herb"] = clamp(estado["doenca_herb"] - random.randint(2, 8), 0, 100)

    if estado["doenca_pred"] > 0 and chance(0.55):
        estado["doenca_pred"] = clamp(estado["doenca_pred"] - random.randint(2, 8), 0, 100)

    return eventos


def checar_fim(estado):
    """
    Condições de fim:
    - plantas zeradas e herbívoros/predadores em colapso prolongado
    - ou o usuário decide parar
    """
    if estado["plantas"] <= 1 and estado["herb"] == 0 and estado["pred"] == 0:
        return True, "☠️ Colapso total: sem plantas e sem animais."
    return False, ""


# =========================
# Intervenções do usuário
# =========================

def menu_intervencoes(estado):
    """
    Avançado: o usuário altera o ecossistema e observa consequências.
    """
    limpar()
    titulo("🛠️ Intervenções (controle do ecossistema)")
    print("1) Irrigar (+água)")
    print("2) Reflorestar (+plantas)")
    print("3) Introduzir herbívoros (+coelhos)")
    print("4) Introduzir predadores (+lobos)")
    print("5) Vacinar (reduz doença)")
    print("6) Voltar")

    op = pedir_opcao("\nEscolha (1-6): ", ["1","2","3","4","5","6"])

    if op == "1":
        qtd = pedir_int("Quantos pontos de água adicionar (0-200)? ", 0, 200)
        estado["agua"] = clamp(estado["agua"] + qtd, 0, 500)
        estado["log"].append(f"🛠️ Intervenção: irrigou +{qtd} água.")
    elif op == "2":
        qtd = pedir_int("Quantos pontos de plantas adicionar (0-300)? ", 0, 300)
        estado["plantas"] = clamp(estado["plantas"] + qtd, 0, 1000)
        estado["log"].append(f"🛠️ Intervenção: reflorestou +{qtd} plantas.")
    elif op == "3":
        qtd = pedir_int("Quantos herbívoros adicionar (0-50)? ", 0, 50)
        estado["herb"] = max(0, estado["herb"] + qtd)
        estado["log"].append(f"🛠️ Intervenção: introduziu +{qtd} herbívoros.")
    elif op == "4":
        qtd = pedir_int("Quantos predadores adicionar (0-20)? ", 0, 20)
        estado["pred"] = max(0, estado["pred"] + qtd)
        estado["log"].append(f"🛠️ Intervenção: introduziu +{qtd} predadores.")
    elif op == "5":
        alvo = pedir_opcao("Vacinar (h)erbívoros, (p)redadores, (a)mbos? ", ["h","p","a"])
        reducao = pedir_int("Quanto reduzir (0-60)? ", 0, 60)
        if alvo in ("h","a"):
            estado["doenca_herb"] = clamp(estado["doenca_herb"] - reducao, 0, 100)
        if alvo in ("p","a"):
            estado["doenca_pred"] = clamp(estado["doenca_pred"] - reducao, 0, 100)
        estado["log"].append(f"🛠️ Intervenção: vacinação reduziu doença em {reducao}.")
    else:
        return


# =========================
# Rodar simulação (loop while)
# =========================

def mostrar_status(estado):
    season = season_by_day(estado["dia"])
    print(f"📅 Dia {estado['dia']} — Estação: {season}")
    print(f"🌿 Plantas: {round_int(estado['plantas'])}/1000")
    print(f"💧 Água: {estado['agua']}/500")
    print(f"🐇 Herbívoros: {estado['herb']}")
    print(f"🐺 Predadores: {estado['pred']}")
    print(f"🧪 Fertilidade: {estado['fertilidade']:.2f}")
    print(f"🦠 Doença (Herb/Pred): {estado['doenca_herb']}/{estado['doenca_pred']}")

def simular_um_dia(estado):
    season = season_by_day(estado["dia"])
    eventos_dia = []

    bonus_crescimento, eventos_clima = aplicar_clima(estado, season)
    eventos_dia += eventos_clima

    eventos_dia.append(crescimento_plantas(estado, bonus_crescimento))
    eventos_dia += consumo_e_reproducao_herbivoros(estado)
    eventos_dia += predacao_e_reproducao_predadores(estado)
    eventos_dia += eventos_de_doenca(estado, season)

    # Log resumido
    resumo = f"Dia {estado['dia']} ({season}) | Plantas {round_int(estado['plantas'])} | Água {estado['agua']} | Herb {estado['herb']} | Pred {estado['pred']}"
    estado["log"].append(resumo)

    estado["dia"] += 1
    return eventos_dia


def ver_log(estado, ultimos=15):
    limpar()
    titulo("📜 Log do Ecossistema")
    logs = estado["log"][-ultimos:]
    if not logs:
        print("(sem log ainda)")
    else:
        for linha in logs:
            print("•", linha)
    pausar()


def main():
    random.seed()  # aleatoriedade real

    estado = criar_estado_inicial()

    limpar()
    titulo("🌎 Simulador de Ecossistema — A Missão da Hikaru Cientista")
    print(
        "Você vai observar um ecossistema ao longo de dias.\n"
        "Tudo muda com o tempo: plantas, água, herbívoros e predadores.\n\n"
        "Seu trabalho: manter o equilíbrio (ou testar o caos 😼).\n"
    )
    dias_max = pedir_int("Quantos dias deseja simular? (30-365) ", 30, 365)
    modo = pedir_opcao("Modo (a)utomático ou (i)nterativo? ", ["a","i"])

    # Loop principal (o ponto pedagógico)
    while estado["dia"] <= dias_max:
        limpar()
        titulo("🔬 Painel do Ecossistema")
        mostrar_status(estado)

        if modo == "i":
            print("\n1) Avançar 1 dia")
            print("2) Avançar 7 dias")
            print("3) Intervenções")
            print("4) Ver log")
            print("5) Encerrar")
            op = pedir_opcao("\nEscolha (1-5): ", ["1","2","3","4","5"])

            if op == "3":
                menu_intervencoes(estado)
                continue
            if op == "4":
                ver_log(estado)
                continue
            if op == "5":
                print("\nEncerrando simulação.")
                break

            passos = 1 if op == "1" else 7
        else:
            # automático: avança em bloco
            passos = 7

        # Roda N dias
        for _ in range(passos):
            if estado["dia"] > dias_max:
                break

            eventos = simular_um_dia(estado)

            fim, motivo = checar_fim(estado)
            if fim:
                limpar()
                titulo("☠️ Fim da Simulação")
                print(motivo)
                mostrar_status(estado)
                pausar()
                return

        # Mostra um resumo do bloco (interativo fica mais divertido)
        if modo == "i":
            print("\n🧾 Eventos recentes:")
            # mostra só alguns eventos do último dia do bloco, pra não poluir
            for e in eventos[:8]:
                print(" -", e)
            pausar()

    limpar()
    titulo("✅ Simulação concluída")
    mostrar_status(estado)
    print("\n🐾 Hikaru Cientista diz: 'Dados! Eu quero dados!'")
    print("Sugestão: veja o LOG e tente entender quando o ecossistema entrou em desequilíbrio.")
    pausar()


if __name__ == "__main__":
    main()