import pygame
import os

#procura o png do fundo na mesma pasta deste arquivo
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from plataformas import criar_fase   # ponto 3: plataformas e obstáculos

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

# Jogador
jogador = pygame.Rect(100, 300, 30, 40)
vel_y = 0
no_chao = False


def reiniciar():
    """Coloca o jogador de volta no começo."""
    global vel_y
    jogador.x = 100
    jogador.y = 300
    vel_y = 0
    for p in plataformas:
        p.resetar()


def plataforma_pisada():
    """Devolve a plataforma em que o jogador está em pé (ou None)."""
    for p in plataformas:
        if (p.solida()
                and jogador.bottom == p.rect.top
                and jogador.right > p.rect.left
                and jogador.left < p.rect.right):
            return p
    return None


#Loop principal
rodando = True
while rodando:
    relogio.tick(FPS)

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False

    teclas = pygame.key.get_pressed()

    #Movimento horizontal
    dx = 0
    if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
        dx = -VELOCIDADE
    if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
        dx = VELOCIDADE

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

    #Pulo
    if (teclas[pygame.K_SPACE] or teclas[pygame.K_UP] or teclas[pygame.K_w]) and no_chao:
        vel_y = FORCA_PULO

    #Gravidade
    vel_y += GRAVIDADE
    jogador.y += vel_y

    #Colisão vertical: pousa ou bate a cabeça em algo no topo
    for p in plataformas:
        if p.solida() and jogador.colliderect(p.rect):
            if vel_y > 0:          # caindo
                jogador.bottom = p.rect.top
                vel_y = 0
            elif vel_y < 0:        # subindo
                jogador.top = p.rect.bottom
                vel_y = 0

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

    for p in plataformas:
        p.desenhar(tela, camera_x)

    pygame.draw.rect(
        tela, JOGADOR, (jogador.x - camera_x, jogador.y, jogador.width, jogador.height)
    )

    pygame.display.flip()

pygame.quit()
