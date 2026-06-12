import pygame
import random
import sys

# --- Inicialização ---
pygame.init()

LARGURA, ALTURA = 800, 600
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Pega Quadrados")

# --- Cores ---
FUNDO    = (20, 20, 30)
VERDE    = (50, 200, 90)
AZUL     = (60, 130, 255)
VERMELHO = (220, 50, 50)
BRANCO   = (240, 240, 245)
AMARELO  = (255, 220, 50)
CINZA    = (120, 120, 140)

# --- Constantes ---
TAM_JOGADOR    = 30
TAM_ALVO       = 25
TAM_PERIGO     = 28
FPS            = 60
PONTOS_VITORIA = 50
NUM_VERMELHOS  = 3
DURACAO_VERM   = 3500   # ms visível na tela
PAUSA_VERM     = 1000   # ms invisível antes de reaparecer

# --- Fontes ---
fonte_placar = pygame.font.SysFont("Segoe UI", 28, bold=True)
fonte_hud    = pygame.font.SysFont("Segoe UI", 18)
fonte_fim    = pygame.font.SysFont("Segoe UI", 56, bold=True)
fonte_sub    = pygame.font.SysFont("Segoe UI", 24)

relogio = pygame.time.Clock()


def posicao_aleatoria(tamanho, margem=10):
    x = random.randint(margem, LARGURA - tamanho - margem)
    y = random.randint(margem + 50, ALTURA - tamanho - margem)
    return x, y


def novo_vermelho(delay=0):
    """Cria um vermelho inativo que vai aparecer após 'delay' ms."""
    agora = pygame.time.get_ticks()
    return {
        "x": 0, "y": 0,
        "ativo": False,
        "proximo_spawn": agora + delay,
        "morte": 0,
    }


def desenhar_quadrado(surf, cor, x, y, tam):
    pygame.draw.rect(surf, cor, (x, y, tam, tam))


def tela_fim(ganhou, placar):
    pygame.mouse.set_visible(True)
    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return False
                if evento.key == pygame.K_r:
                    return True

        tela.fill(FUNDO)
        msg      = "VOCÊ VENCEU!" if ganhou else "GAME OVER"
        cor_msg  = AMARELO if ganhou else VERMELHO
        surf_msg = fonte_fim.render(msg, True, cor_msg)
        surf_sub = fonte_sub.render(f"Pontuação final: {placar}", True, BRANCO)
        surf_dic = fonte_hud.render("R para jogar de novo   |   ESC para sair", True, CINZA)
        tela.blit(surf_msg, surf_msg.get_rect(center=(LARGURA//2, ALTURA//2 - 60)))
        tela.blit(surf_sub, surf_sub.get_rect(center=(LARGURA//2, ALTURA//2 + 10)))
        tela.blit(surf_dic, surf_dic.get_rect(center=(LARGURA//2, ALTURA//2 + 60)))
        pygame.display.flip()
        relogio.tick(FPS)


def main():
    while True:
        placar = 0
        azul_x, azul_y = posicao_aleatoria(TAM_ALVO)

        # Cada vermelho começa com delay diferente para não aparecerem juntos
        vermelhos = [novo_vermelho(delay=i * 1000) for i in range(NUM_VERMELHOS)]

        pygame.mouse.set_visible(False)

        while True:
            agora = pygame.time.get_ticks()
            relogio.tick(FPS)

            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

            # --- Posição do jogador ---
            mx, my = pygame.mouse.get_pos()
            jog_x = mx - TAM_JOGADOR // 2
            jog_y = my - TAM_JOGADOR // 2
            rect_jogador = pygame.Rect(jog_x, jog_y, TAM_JOGADOR, TAM_JOGADOR)

            # --- Colisão com azul ---
            if rect_jogador.colliderect(pygame.Rect(azul_x, azul_y, TAM_ALVO, TAM_ALVO)):
                placar += 1
                azul_x, azul_y = posicao_aleatoria(TAM_ALVO)

            # --- Atualiza cada vermelho ---
            for v in vermelhos:
                if not v["ativo"]:
                    # Esperando para aparecer
                    if agora >= v["proximo_spawn"]:
                        v["x"], v["y"] = posicao_aleatoria(TAM_PERIGO)
                        v["ativo"] = True
                        v["morte"] = agora + DURACAO_VERM
                else:
                    rect_v = pygame.Rect(v["x"], v["y"], TAM_PERIGO, TAM_PERIGO)
                    if rect_jogador.colliderect(rect_v):
                        # Tocou: perde ponto, entra em pausa
                        placar = max(0, placar - 1)
                        v["ativo"] = False
                        v["proximo_spawn"] = agora + PAUSA_VERM
                    elif agora >= v["morte"]:
                        # Tempo esgotou: entra em pausa
                        v["ativo"] = False
                        v["proximo_spawn"] = agora + PAUSA_VERM

            # --- Checa vitória ---
            if placar >= PONTOS_VITORIA:
                if tela_fim(ganhou=True, placar=placar):
                    break
                else:
                    pygame.quit()
                    sys.exit()

            # --- Desenho ---
            tela.fill(FUNDO)

            desenhar_quadrado(tela, AZUL, azul_x, azul_y, TAM_ALVO)

            for v in vermelhos:
                if v["ativo"]:
                    tempo_rest = v["morte"] - agora
                    if tempo_rest > 1000 or (agora // 200) % 2 == 0:
                        desenhar_quadrado(tela, VERMELHO, v["x"], v["y"], TAM_PERIGO)

            desenhar_quadrado(tela, VERDE, jog_x, jog_y, TAM_JOGADOR)

            # --- HUD ---
            label  = fonte_hud.render("PLACAR", True, CINZA)
            numero = fonte_placar.render(f"{placar} / {PONTOS_VITORIA}", True, AMARELO)
            tela.blit(label,  (LARGURA - 150, 10))
            tela.blit(numero, (LARGURA - 10 - numero.get_width(), 28))
            tela.blit(fonte_hud.render("ESC para sair", True, CINZA), (8, ALTURA - 22))

            pygame.display.flip()


if __name__ == "__main__":
    main()