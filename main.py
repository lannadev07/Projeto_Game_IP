import pygame
import os

# procura o png do fundo na mesma pasta deste arquivo
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from plataformas import criar_fase              # ponto 3: plataformas e obstáculos
import agua                                     # ponto 2: água, chuva, nado, oxigênio e vida
from perigos import Perigos, forca_correnteza   # ponto 4: perigos
import efeitos                                  # ponto 5: chuva intensa, tempestade e relâmpagos
import telas                                    # ponto 6: HUD, meta e telas finais
import audio                                    # ponto 6: som e música

audio.preparar()
pygame.init()
audio.iniciar()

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

# Plano de fundo
fundo = pygame.image.load("fundo.png").convert()
proporcao = ALTURA / fundo.get_height()
fundo = pygame.transform.scale(fundo, (int(fundo.get_width() * proporcao), ALTURA))
largura_fundo = fundo.get_width()

CEU = (120, 190, 255)
JOGADOR = (240, 200, 40)

# Plataformas da fase
plataformas = criar_fase()

# Sistemas do jogo
lago = agua.Agua()
chuva = agua.Chuva(LARGURA, ALTURA)
status = agua.Status()
perigos = Perigos(plataformas, LARGURA, LARGURA_FASE)
clima = efeitos.Clima(LARGURA, ALTURA)

chao_fim = next(
    (p.rect.top for p in reversed(plataformas)
     if p.tipo == "normal" and p.rect.right >= LARGURA_FASE - 200),
    400,
)
meta = telas.Meta(LARGURA_FASE, chao_fim)
tela_final = telas.TelaFinal(LARGURA, ALTURA)

TECLAS_PULO = (pygame.K_SPACE, pygame.K_UP, pygame.K_w)
TECLAS_REINICIAR = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)

# Sprite do personagem (None desenha o retângulo)
ARTE_JOGADOR = None
sprite_jogador = pygame.image.load(ARTE_JOGADOR).convert_alpha() if ARTE_JOGADOR else None

# Jogador e estado da partida
jogador = pygame.Rect(100, 300, 30, 40)
vel_y = 0
no_chao = False
estava_na_agua = False
resto_x = 0.0     # fração de pixel da correnteza
resto_y = 0.0     # fração de pixel da queda lenta na água
tempo_nado = 99   # frames desde a última braçada
estado = "jogando"
frames_fase = 0
bloqueia_pulo = False


def reiniciar():
    """Coloca o jogador e todos os sistemas de volta no começo."""
    global vel_y, no_chao, estava_na_agua, resto_x, resto_y, tempo_nado
    global estado, frames_fase, bloqueia_pulo
    jogador.x = 100
    jogador.y = 300
    vel_y = 0
    no_chao = False
    estava_na_agua = False
    for p in plataformas:
        p.resetar()
    resto_x = 0.0
    resto_y = 0.0
    tempo_nado = 99
    estado = "jogando"
    frames_fase = 0
    bloqueia_pulo = True
    lago.reiniciar()
    chuva.reiniciar()
    status.reiniciar()
    perigos.reiniciar()
    clima.reiniciar()
    audio.musica_iniciar()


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


def calcular_camera():
    camera_x = jogador.centerx - LARGURA // 2
    return max(0, min(camera_x, LARGURA_FASE - LARGURA))


def desenhar_cena(camera_x):
    # Fundo com paralaxe
    deslocamento = -(camera_x * 0.3) % largura_fundo
    tela.blit(fundo, (deslocamento - largura_fundo, 0))
    tela.blit(fundo, (deslocamento, 0))

    lago.desenhar_fundo(tela, camera_x)
    perigos.desenhar_fundo(tela, camera_x)

    for p in plataformas:
        p.desenhar(tela, camera_x)

    meta.desenhar(tela, camera_x, frames_fase)
    perigos.desenhar_frente(tela, camera_x)
    desenhar_jogador(camera_x)

    lago.desenhar_frente(tela, camera_x)
    clima.desenhar_chuva(tela)
    clima.desenhar_escuridao(tela, (jogador.centerx - camera_x, jogador.centery))
    telas.desenhar_hud(tela, status, chuva.intensidade, perigos.invencivel)


def encerrar(tipo):
    global estado
    camera_x = calcular_camera()
    desenhar_cena(camera_x)
    estado = "fim"
    audio.musica_parar()
    audio.tocar(tipo)
    tela_final.iniciar(tipo, tela, frames_fase // FPS)


audio.musica_iniciar()

# Loop principal
rodando = True
while rodando:
    relogio.tick(FPS)

    pulo_apertou = False   # botão de pulo apertado neste frame (braçadas)
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False
        elif evento.type == pygame.KEYDOWN:
            if estado == "fim":
                if evento.key in TECLAS_REINICIAR and tela_final.pode_reiniciar():
                    reiniciar()
            else:
                if evento.key in TECLAS_PULO:
                    pulo_apertou = True
                elif evento.key == pygame.K_r:      # troca a fase da chuva
                    chuva.proxima_fase()

    if estado == "fim":
        tela_final.atualizar()
        tela_final.desenhar(tela)
        pygame.display.flip()
        continue

    frames_fase += 1
    teclas = pygame.key.get_pressed()
    pulo_segurando = teclas[pygame.K_SPACE] or teclas[pygame.K_UP] or teclas[pygame.K_w]
    if bloqueia_pulo:
        if not pulo_segurando:
            bloqueia_pulo = False
        else:
            pulo_segurando = False
            pulo_apertou = False

    # Chuva, nível da água e efeitos visuais de tempestade
    chuva.atualizar(lago.nivel)
    lago.atualizar(chuva.intensidade)
    clima.atualizar(chuva.intensidade, lago.nivel)
    if clima.trovao():
        audio.tocar("trovao")
    audio.musica_volume(audio.VOLUME_MUSICA * (1.0 - 0.55 * clima.tempestade))

    nadando = agua.na_agua(jogador, lago.nivel)
    if nadando and not estava_na_agua:
        audio.tocar("splash")
    estava_na_agua = nadando

    # Movimento horizontal (na água: mais lento e arrastado pela correnteza)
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

    # Anda apenas dentro do limite da fase
    if jogador.left < 0:
        jogador.left = 0
    if jogador.right > LARGURA_FASE:
        jogador.right = LARGURA_FASE

    # Pulo (na água o botão vira nado: várias braçadas seguidas)
    if nadando:
        tempo_nado += 1
        if ((pulo_apertou and tempo_nado >= agua.NADO_MIN_APERTO)
                or (pulo_segurando and tempo_nado >= agua.NADO_MIN_SEGURAR)):
            vel_y = min(vel_y, agua.impulso_de_nado(jogador, lago.nivel, no_chao))
            tempo_nado = 0
            audio.tocar("nado")
    elif pulo_segurando and no_chao:
        vel_y = FORCA_PULO
        audio.tocar("pulo")

    # Gravidade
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

    # Colisão vertical: pousa ou bate a cabeça em algo no topo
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

    # Em qual plataforma o jogador está pisando?
    pisada = plataforma_pisada()
    no_chao = pisada is not None
    if no_chao:
        vel_y = 0

    # Atualiza plataformas (afundar, sumir, voltar)
    for p in plataformas:
        desceu = p.atualizar(p is pisada, dx == 0, jogador)
        if p is pisada:
            jogador.y += desceu    # o jogador desce junto com a plataforma

    # Perigos: movem e descontam de status.vida; depois o afogamento
    if perigos.atualizar(jogador, status, lago, chuva):
        audio.tocar("dano")

    morreu = status.atualizar(agua.cabeca_submersa(jogador, lago.nivel))

    # Condições de vitória e derrota
    if meta.tocou(jogador):
        encerrar("vitoria")
    elif morreu or jogador.top > ALTURA + 200:
        if jogador.top > ALTURA + 200:
            status.vida = 0.0
        encerrar("derrota")
    else:
        desenhar_cena(calcular_camera())

    pygame.display.flip()

pygame.quit()
