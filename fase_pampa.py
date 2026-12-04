import pygame
import os

#procura o png do fundo na mesma pasta deste arquivo
os.chdir(os.path.dirname(os.path.abspath(__file__)))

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
TERRA = (110, 70, 40)
PLATAFORMA = (90, 160, 60)
JOGADOR = (240, 200, 40)

#caracterização das plataformas
plataformas = [
    pygame.Rect(0, 400, 900, 50),       # chão inicial
    pygame.Rect(1100, 400, 600, 50),    # chão do meio (há um buraco antes)
    pygame.Rect(1900, 400, 1100, 50),   # chão final
    pygame.Rect(400, 320, 150, 20),     # plataformas no ar
    pygame.Rect(700, 250, 150, 20),
    pygame.Rect(950, 330, 120, 20),
    pygame.Rect(1750, 330, 120, 20),
    pygame.Rect(2200, 300, 150, 20),
    pygame.Rect(2500, 230, 150, 20),
]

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
        if jogador.colliderect(p):
            if dx > 0:
                jogador.right = p.left
            elif dx < 0:
                jogador.left = p.right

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
    no_chao = False

    #Colisão vertical: pousa ou bate a cabeça em algo no topo
    for p in plataformas:
        if jogador.colliderect(p):
            if vel_y > 0:          # caindo
                jogador.bottom = p.top
                vel_y = 0
                no_chao = True
            elif vel_y < 0:        # subindo
                jogador.top = p.bottom
                vel_y = 0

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
        retangulo = pygame.Rect(p.x - camera_x, p.y, p.width, p.height)
        pygame.draw.rect(tela, TERRA, retangulo)
        #Faixa verde em cima, parecendo grama, onde o jogador vai andar
        pygame.draw.rect(tela, PLATAFORMA, (retangulo.x, retangulo.y, retangulo.width, 8))

    pygame.draw.rect(
        tela, JOGADOR, (jogador.x - camera_x, jogador.y, jogador.width, jogador.height)
    )

    pygame.display.flip()

pygame.quit()
