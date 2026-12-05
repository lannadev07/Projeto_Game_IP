import pygame
import os

#procura o png do fundo na mesma pasta deste arquivo
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from plataformas import criar_fase   # ponto 3: plataformas e obstáculos
import agua                          # ponto 2: água, chuva, nado, oxigênio e vida
from perigos import Perigos, forca_correnteza   # ponto 4: perigos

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

#água, chuva, oxigênio/vida e perigos (ajustes em agua.py e perigos.py)
lago = agua.Agua()
chuva = agua.Chuva(LARGURA, ALTURA)
status = agua.Status()
perigos = Perigos(plataformas, LARGURA, LARGURA_FASE)
TECLAS_PULO = (pygame.K_SPACE, pygame.K_UP, pygame.K_w)

#sprite do personagem (None desenha o retângulo)
ARTE_JOGADOR = None
sprite_jogador = pygame.image.load(ARTE_JOGADOR).convert_alpha() if ARTE_JOGADOR else None

# Jogador
jogador = pygame.Rect(100, 300, 30, 40)
vel_y = 0
no_chao = False
resto_x = 0.0     # fração de pixel da correnteza
resto_y = 0.0     # fração de pixel da queda lenta na água
tempo_nado = 99   # frames desde a última braçada


def reiniciar():
    """Coloca o jogador de volta no começo."""
    global vel_y, resto_x, resto_y, tempo_nado
    jogador.x = 100
    jogador.y = 300
    vel_y = 0
    for p in plataformas:
        p.resetar()
    resto_x = 0.0
    resto_y = 0.0
    tempo_nado = 99
    lago.reiniciar()
    chuva.reiniciar()
    status.reiniciar()
    perigos.reiniciar()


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
    """Desenha o personagem; some em frames alternados quando invencível."""
    if perigos.piscando():
        return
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

    pulo_apertou = False   # botão de pulo apertado neste frame (braçadas)
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False
        elif evento.type == pygame.KEYDOWN:
            if evento.key in TECLAS_PULO:
                pulo_apertou = True
            elif evento.key == pygame.K_r:              # troca a fase da chuva
                chuva.proxima_fase()

    teclas = pygame.key.get_pressed()
    pulo_segurando = teclas[pygame.K_SPACE] or teclas[pygame.K_UP] or teclas[pygame.K_w]

    #Chuva e nível da água
    chuva.atualizar(lago.nivel)
    lago.atualizar(chuva.intensidade)
    nadando = agua.na_agua(jogador, lago.nivel)

    #Movimento horizontal (na água: mais lento e arrastado pela correnteza)
    vel_h = max(1, int(VELOCIDADE * (agua.AGUA_FATOR_VEL if nadando else 1)))
    dx = 0
    if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
        dx = -vel_h
    if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
        dx = vel_h

    empuxo = 0
    if nadando:
        resto_x += forca_correnteza(chuva.intensidade)
        empuxo = int(resto_x)
        resto_x -= empuxo
    else:
        resto_x = 0.0
    passo_x = dx + empuxo

    jogador.x += passo_x
    # Colisão horizontal
    for p in plataformas:
        if p.solida() and jogador.colliderect(p.rect):
            if passo_x > 0:
                jogador.right = p.rect.left
            elif passo_x < 0:
                jogador.left = p.rect.right

    #Anda apenas dentro do limite da fase
    if jogador.left < 0:
        jogador.left = 0
    if jogador.right > LARGURA_FASE:
        jogador.right = LARGURA_FASE

    #Pulo (na água o botão vira nado: várias braçadas seguidas)
    if nadando:
        tempo_nado += 1
        if ((pulo_apertou and tempo_nado >= agua.NADO_MIN_APERTO)
                or (pulo_segurando and tempo_nado >= agua.NADO_MIN_SEGURAR)):
            vel_y = min(vel_y, agua.impulso_de_nado(jogador, lago.nivel, no_chao))
            tempo_nado = 0
    elif pulo_segurando and no_chao:
        vel_y = FORCA_PULO

    #Gravidade
    if nadando:
        vel_y = (vel_y + agua.AGUA_GRAVIDADE) * agua.AGUA_ATRITO
        if vel_y > agua.AGUA_QUEDA_MAX:
            vel_y = max(agua.AGUA_QUEDA_MAX, vel_y * agua.AGUA_ATRITO_ENTRADA)
        passo = vel_y + resto_y          # o Rect só guarda pixels inteiros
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

    #Perigos: movem e descontam de status.vida; depois o afogamento
    perigos.atualizar(jogador, status, lago, chuva)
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

    lago.desenhar_fundo(tela, camera_x)
    perigos.desenhar_fundo(tela, camera_x)

    for p in plataformas:
        p.desenhar(tela, camera_x)

    perigos.desenhar_frente(tela, camera_x)
    desenhar_jogador(camera_x)

    lago.desenhar_frente(tela, camera_x)
    chuva.desenhar(tela)
    agua.desenhar_hud(tela, status, chuva)

    pygame.display.flip()

pygame.quit()
