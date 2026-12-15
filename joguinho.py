import time
import sys
import random
import os

# --- Configurações do Jogo ---

NOME_DO_JOGO = "Ataque Arcana"
MAX_JOGADORES = 6
VIDA_INICIAL = 100

GOLPES = {
    1: {"nome": "Bomba de Plasma", "dano_percentual": 0.20, "tipo": "ataque"},
    2: {"nome": "Raio de Zeus", "dano_percentual": 0.40, "tipo": "ataque"},
    3: {"nome": "Poção de Cura", "cura_percentual": 0.50, "tipo": "cura"},
}

# --- Funções Auxiliares ---

def type_print(text, delay=0.03):
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()

def print_normal(text):
    print(text)

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

# --- Classe do Jogador/Criatura ---

class Jogador:
    def __init__(self, nickname):
        self.nickname = nickname
        self.vida_atual = VIDA_INICIAL
        self.golpe_cooldown = {golpe_id: 0 for golpe_id in GOLPES.keys()}

    def aplicar_dano(self, dano):
        self.vida_atual -= dano
        if self.vida_atual < 0:
            self.vida_atual = 0

    def curar(self, cura):
        self.vida_atual += cura
        if self.vida_atual > VIDA_INICIAL:
            self.vida_atual = VIDA_INICIAL

    def __str__(self):
        return f"{self.nickname} | Vida: {self.vida_atual:.0f}%"

# --- Lógica de Inicialização ---

def pegar_nicknames():
    jogadores = []

    type_print(f"Seja bem-vindo(a) ao {NOME_DO_JOGO}!", delay=0.05)
    type_print(f"Para começar, digite o nickname dos jogadores (mínimo 2, máximo {MAX_JOGADORES}).")
    type_print(f"Para iniciar o jogo, digite a palavra 'começar'.\n")

    while len(jogadores) < MAX_JOGADORES:
        prompt = f"Nickname {len(jogadores) + 1} (ou 'começar'): "

        sys.stdout.write(prompt)
        sys.stdout.flush()

        nickname = input().strip()

        if nickname.lower() == "começar":
            break

        if nickname:
            jogadores.append(Jogador(nickname))
            print_normal(f"• {nickname} adicionado(a)!")

        if len(jogadores) == MAX_JOGADORES:
             print_normal("\nLimite máximo de jogadores atingido!")
             break

    if len(jogadores) < 2:
        print_normal("\nO jogo só começa com pelo menos 2 jogadores! Reinicie para inserir mais nomes.")
        sys.exit()

    print_normal("\nVamos começar!\n")
    return jogadores

# --- Lógica da Batalha ---

def exibir_status_batalha(atacante, oponente):
    """Exibe o status atual e os golpes disponíveis."""
    print_normal("---------------------------------------")
    print_normal(f"  {atacante.nickname} (Sua Vez) VS {oponente.nickname}\n")
    print_normal(f"  {atacante}")
    print_normal(f"  {oponente}")
    print_normal("---------------------------------------")
    print_normal("Escolha seu golpe:")

    for id, golpe in GOLPES.items():
        cooldown = atacante.golpe_cooldown[id]
        status = f"Recarga: {cooldown} turnos" if cooldown > 0 else "PRONTO"

        if golpe["tipo"] == "ataque":
            print_normal(f"  {id}. {golpe['nome']} | Dano: {int(golpe['dano_percentual'] * 100)}% | {status}")
        elif golpe["tipo"] == "cura":
            print_normal(f"  {id}. {golpe['nome']} | Cura: {int(golpe['cura_percentual'] * 100)}% | {status}")

def processar_golpe(atacante, oponente, escolha_id):
    golpe = GOLPES[escolha_id]
    nome_golpe = golpe["nome"]

    # 1. Aplicar 2 turnos
    atacante.golpe_cooldown[escolha_id] = 2

    # 2. Aplicar o Efeito do Golpe
    if golpe["tipo"] == "ataque":
        dano = VIDA_INICIAL * golpe["dano_percentual"]
        oponente.aplicar_dano(dano)

        # Ataque (Bomba de Plasma ou Raio de Zeus)
        print_normal(f"\n{atacante.nickname} usou {nome_golpe}!")
        print_normal(f"{oponente.nickname} sofreu {int(dano)} de dano!")

    elif golpe["tipo"] == "cura":
        cura = VIDA_INICIAL * golpe["cura_percentual"]
        atacante.curar(cura)

        # Ação de Cura
        print_normal(f"\n{atacante.nickname} usou {nome_golpe}!")
        type_print(">> Poção de Cura: Você recupera 50% da vida! <<", delay=0.05)
        print_normal(f"{atacante.nickname} curou {int(cura)} de vida! Vida atual: {atacante.vida_atual:.0f}%")

def atualizar_cooldown(jogador):
    for id in jogador.golpe_cooldown.keys():
        if jogador.golpe_cooldown[id] > 0:
            jogador.golpe_cooldown[id] -= 1


def loop_batalha(jogadores):
    indice_atual = 0

    while True:
        clear_screen()
        atacante = jogadores[indice_atual]

        # próximo jogador (oponente) na lista, em loop
        oponente = jogadores[(indice_atual + 1) % len(jogadores)]

        exibir_status_batalha(atacante, oponente)

        while True:
            try:
                escolha = int(input("\nDigite o NÚMERO do golpe: "))
                if escolha not in GOLPES:
                    print_normal("Opção inválida. Tente novamente.")
                    continue

                if atacante.golpe_cooldown[escolha] > 0:
                    print_normal(f"O golpe '{GOLPES[escolha]['nome']}' está em recarga. Tente outro golpe!")
                    continue

                # Se a escolha for válida e não estiver em turno certo, processa e sai do loop
                break
            except ValueError:
                print_normal("Entrada inválida. Digite apenas o NÚMERO do golpe.")

        # Processar e aplicar o golpe
        processar_golpe(atacante, oponente, escolha)

        # Indentificação de ganhador e perdedor
        if oponente.vida_atual <= 0:
            print_normal("\n---------------------------------------")
            print_normal(f"{oponente.nickname}, VOCÊ FOI DERROTADO!\n")
            print_normal(f"PARABÉNS, {atacante.nickname}! Você venceu a batalha!")
            print_normal("---------------------------------------")
            return

        # Atualização do turno do atacante
        atualizar_cooldown(atacante)

        # Preparar para o próximo turno (apenas se o jogo não terminou)
        print_normal("\nTurno encerrado. Pressione ENTER para continuar...")
        input()

        # Passa para o próximo jogador da lista
        indice_atual = (indice_atual + 1) % len(jogadores)


# --- Função Principal ---

if __name__ == "__main__":
    try:
        clear_screen()

        # 1. Introdução e Nicknames
        jogadores = pegar_nicknames()

        # 2. Início do Jogo
        if jogadores:
            # Regras do Jogo
            type_print("\n===== REGRAS DO JOGO =====", delay=0.04)
            type_print





            (f"1. Vida inicial: {VIDA_INICIAL}%.")
            type_print("2. A 'Poção de Cura (50% de cura)' só pode ser usada se o jogador tiver menos de 100% de vida.")
            type_print("3. Qualquer golpe só pode ser reutilizado após 2 turnos.")
            type_print("4. O objetivo é reduzir a vida do oponente para 0%.")
            type_print("5. Os jogadores se enfrentam em sequência (Jogador 1 ataca Jogador 2, Jogador 2 ataca Jogador 3, etc.).")
            print_normal("\nPreparar para a Batalha! Pressione ENTER.")
            input()

            # 3. Execução da Batalha
            loop_batalha(jogadores)

    except KeyboardInterrupt:
        print("\n\nBtalha Encerrada.")