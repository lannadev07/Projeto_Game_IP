import pygame
import os

#procura o png do fundo na mesma pasta deste arquivo
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from plataformas import criar_fase   # ponto 3: plataformas e obstáculos
import agua                          # [PARTE 2] água, chuva, nado, oxigênio e vida

pygame.init()

LARGURA = 800          # largura da janela
ALTURA = 450           # altura da janela
LARGURA_FASE = 3000    # tamanho total da fase (maior que a janela)
FPS = 60

GRAVIDADE = 0.5
VELOCIDADE = 5
FORCA_PULO = -11

tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("El Niño - Fase Pampa")
relogio = pygame.time.Clock()

#Plano de fundo
fundo = pygame.image.load("fundo.png").convert()
proporcao = ALTURA / fundo.get_height()
fundo = pygame.transform.scale(fundo, (int(fundo.get_width() * proporcao), ALTURA))
largura_fundo = fundo.get_width()

CEU = (120, 190, 255)
JOGADOR = (240, 200, 40)

#caracterização das plataformas (ver plataformas.py)
plataformas = criar_fase()

# [PARTE 2] Água, chuva e status (oxigênio/vida). Os ajustes ficam no começo do agua.py
lago = agua.Agua()
chuva = agua.Chuva(LARGURA, ALTURA)
status = agua.Status()
TECLAS_PULO = (pygame.K_SPACE, pygame.K_UP, pygame.K_w)

# [PARTE 2] Arte oficial do personagem: troque None pelo caminho do PNG (ex.: "explorador.png")
ARTE_JOGADOR = None
sprite_jogador = pygame.image.load(ARTE_JOGADOR).convert_alpha() if ARTE_JOGADOR else None

# Jogador
jogador = pygame.Rect(100, 300, 30, 40)
vel_y = 0
no_chao = False
resto_y = 0.0     # [PARTE 2] fração de pixel acumulada (a queda lenta na água usa isso)
tempo_nado = 99   # [PARTE 2] frames desde a última braçada


def reiniciar():
    """Coloca o jogador de volta no começo."""
    global vel_y, resto_y, tempo_nado
    jogador.x = 100
    jogador.y = 300
    vel_y = 0
    for p in plataformas:
        p.resetar()
    resto_y = 0.0            # [PARTE 2] a fase recomeça seca, com oxigênio e vida cheios
    tempo_nado = 99
    lago.reiniciar()
    chuva.reiniciar()
    status.reiniciar()


def plataforma_pisada():
    """Devolve a plataforma em que o jogador está em pé (ou None)."""
    for p in plataformas:
        if (p.solida()
                and jogador.bottom == p.rect.top
                and jogador.right > p.rect.left
                and jogador.left < p.rect.right):
            return p
    return None


def desenhar_jogador(camera_x):
    """ARTE: personagem. Provisório: retângulo amarelo. Use ARTE_JOGADOR para o sprite oficial."""
    if sprite_jogador:
        tela.blit(sprite_jogador, (jogador.x - camera_x, jogador.y))
    else:
        pygame.draw.rect(
            tela, JOGADOR, (jogador.x - camera_x, jogador.y, jogador.width, jogador.height)
        )


#Loop principal
rodando = True
while rodando:
    relogio.tick(FPS)

    pulo_apertou = False   # [PARTE 2] o botão de pulo foi apertado neste frame (para as braçadas)
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False
        elif evento.type == pygame.KEYDOWN:             # [PARTE 2]
            if evento.key in TECLAS_PULO:
                pulo_apertou = True
            elif evento.key == pygame.K_r:              # tecla de teste: muda a fase da chuva
                chuva.proxima_fase()

    teclas = pygame.key.get_pressed()
    pulo_segurando = teclas[pygame.K_SPACE] or teclas[pygame.K_UP] or teclas[pygame.K_w]

    # [PARTE 2] Chuva e nível da água (a água segue a intensidade da chuva)
    chuva.atualizar(lago.nivel)
    lago.atualizar(chuva.intensidade)
    nadando = agua.na_agua(jogador, lago.nivel)

    #Movimento horizontal (na água: mais lento)
    vel_h = max(1, int(VELOCIDADE * (agua.AGUA_FATOR_VEL if nadando else 1)))   # [PARTE 2]
    dx = 0
    if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
        dx = -vel_h
    if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
        dx = vel_h

    jogador.x += dx
    # Colisão horizontal
    for p in plataformas:
        if p.solida() and jogador.colliderect(p.rect):
            if dx > 0:
                jogador.right = p.rect.left
            elif dx < 0:
                jogador.left = p.rect.right

    #Anda apenas dentro do limite da fase
    if jogador.left < 0:
        jogador.left = 0
    if jogador.right > LARGURA_FASE:
        jogador.right = LARGURA_FASE

    #Pulo (na água o botão vira "nado": várias braçadas, uma atrás da outra)
    if nadando:                                                                  # [PARTE 2]
        tempo_nado += 1
        if ((pulo_apertou and tempo_nado >= agua.NADO_MIN_APERTO)
                or (pulo_segurando and tempo_nado >= agua.NADO_MIN_SEGURAR)):
            vel_y = min(vel_y, agua.impulso_de_nado(jogador, lago.nivel, no_chao))
            tempo_nado = 0
    elif pulo_segurando and no_chao:
        vel_y = FORCA_PULO

    #Gravidade
    if nadando:                                                                  # [PARTE 2]
        vel_y = (vel_y + agua.AGUA_GRAVIDADE) * agua.AGUA_ATRITO                 # gravidade leve
        if vel_y > agua.AGUA_QUEDA_MAX:
            vel_y = max(agua.AGUA_QUEDA_MAX, vel_y * agua.AGUA_ATRITO_ENTRADA)   # freia a queda
        passo = vel_y + resto_y          # o Rect só guarda pixels inteiros: acumula a fração
        mover = int(passo)
        resto_y = passo - mover
        jogador.y += mover
    else:
        resto_y = 0.0
        vel_y += GRAVIDADE
        jogador.y += vel_y

    #Colisão vertical: pousa ou bate a cabeça em algo no topo
    for p in plataformas:
        if p.solida() and jogador.colliderect(p.rect):
            if vel_y > 0:          # caindo
                jogador.bottom = p.rect.top
                vel_y = 0
                resto_y = 0.0
            elif vel_y < 0:        # subindo
                jogador.top = p.rect.bottom
                vel_y = 0
                resto_y = 0.0

    #Em qual plataforma o jogador está pisando?
    pisada = plataforma_pisada()
    no_chao = pisada is not None
    if no_chao:
        vel_y = 0

    #Atualiza plataformas (afundar, sumir, voltar)
    for p in plataformas:
        desceu = p.atualizar(p is pisada, dx == 0, jogador)
        if p is pisada:
            jogador.y += desceu    # o jogador desce junto com a plataforma

    # [PARTE 2] Afogamento: cabeça submersa gasta oxigênio; sem oxigênio, gasta vida
    if status.atualizar(agua.cabeca_submersa(jogador, lago.nivel)):
        reiniciar()

    #Caiu no buraco: volta ao início
    if jogador.top > ALTURA + 200:
        reiniciar()

    #Câmera acompanhando o jogador
    camera_x = jogador.centerx - LARGURA // 2
    camera_x = max(0, min(camera_x, LARGURA_FASE - LARGURA))

    #Fundo se move devagar
    deslocamento = -(camera_x * 0.3) % largura_fundo
    tela.blit(fundo, (deslocamento - largura_fundo, 0))
    tela.blit(fundo, (deslocamento, 0))

    lago.desenhar_fundo(tela, camera_x)       # [PARTE 2] água atrás das plataformas

    for p in plataformas:
        p.desenhar(tela, camera_x)

    desenhar_jogador(camera_x)

    lago.desenhar_frente(tela, camera_x)      # [PARTE 2] água na frente (efeito de submerso)
    chuva.desenhar(tela)                      # [PARTE 2]
    agua.desenhar_hud(tela, status, chuva)    # [PARTE 2]

    pygame.display.flip()

pygame.quit()
