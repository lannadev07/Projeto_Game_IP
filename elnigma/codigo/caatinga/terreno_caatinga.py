"""terreno da Caatinga desenhado por código (pixel art), no mesmo esquema da Amazônia.

A Amazônia monta o chão e os galhos pixel por pixel numa grade pequena e depois
amplia com nearest-neighbor. Aqui é a mesma ideia, só que com as cores tiradas do
chao_fase_1.png (amarelo seco no topo, terra alaranjada, roxo escuro no fundo).

- chão:       cada "ilha" de chão vira uma imagem (1 pixel de arte = 3 px do jogo)
- plataforma: laje flutuante de terra seca  (1 pixel de arte = 2 px do jogo)
- calango:    lagartinho que anda pelo chão e foge quando o jogador chega perto
"""
import math
import random

import pygame

PX_CHAO = 3          #igual ao tile do chão da Amazônia
PX_PLATAFORMA = 2    #igual ao galho da Amazônia

# paleta (tirada do chao_fase_1.png)
CONTORNO = (52, 28, 52)
AMARELO_LUZ = (255, 240, 116)
OURO = (248, 190, 60)
LARANJA = (240, 144, 40)
OCRE = (206, 110, 44)
TERRA_CLARA = (190, 92, 44)
TERRA = (168, 76, 46)
TERRA_MEDIA = (144, 64, 56)
TERRA_ESCURA = (120, 56, 64)
ROXO = (96, 52, 78)
ROXO_ESCURO = (88, 48, 80)

# degradê do chão, de cima pra baixo (vai da terra alaranjada até o roxo do fundo)
DEGRADE_CHAO = [
    (190, 92, 44), (176, 82, 44), (168, 76, 46), (152, 66, 52), (144, 64, 56),
    (128, 58, 62), (112, 54, 70), (96, 52, 78), (88, 48, 80),
]

# mato seco e pedras
MATO_BASE = (181, 149, 23)
MATO_AMARELO = (229, 172, 8)
MATO_CLARO = (255, 214, 60)
MATO_VERDE = (96, 140, 40)
MATO_VERDE_CLARO = (150, 180, 50)
PEDRA_CONTORNO = (70, 44, 80)
PEDRA_LUZ = (222, 150, 136)
PEDRA_MEIA = (162, 101, 127)
PEDRA_SOMBRA = (112, 64, 100)


def _ruido(x, y, semente):
    """número "aleatório" fixo pra cada (x, y): a imagem sai igual toda vez"""
    n = (x * 374761393 + y * 668265263 + semente * 982451653) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536.0


def _ponto(s, x, y, cor):
    if 0 <= x < s.get_width() and 0 <= y < s.get_height():
        s.set_at((x, y), cor)


def _mistura_degrade(pos, x, y, semente):
    """escolhe a cor do degradê com um pouco de pontilhado (fica com cara de pixel art)"""
    pos = max(0.0, min(len(DEGRADE_CHAO) - 1.0, pos))
    i0 = int(pos)
    frac = pos - i0
    limiar = 0.6 * _ruido(x, y, semente) + 0.4 * ((x & 1) * 0.5 + (y & 1) * 0.25 + 0.125)
    i = min(len(DEGRADE_CHAO) - 1, i0 + (1 if frac > limiar else 0))
    return DEGRADE_CHAO[i]


#mato e pedras
def _tufo(s, cx, ybase, rng, altura_max=6):
    """touceira de capim seco: lâminas que saem de um ponto e se abrem"""
    verde = rng.random() < 0.3
    lamina_n = rng.randint(4, 7)
    for i in range(lamina_n):
        dx = i - (lamina_n - 1) / 2
        altura = max(2, rng.randint(3, altura_max) - int(abs(dx) * 0.4))
        inclina = dx * 0.5 + rng.uniform(-0.25, 0.25)
        for k in range(altura + 1):
            x = round(cx + inclina * k)
            y = ybase - k
            if k == 0:
                cor = MATO_BASE
            elif k >= altura:
                cor = MATO_VERDE_CLARO if verde and i % 2 == 0 else MATO_CLARO
            elif verde and i % 2 == 0:
                cor = MATO_VERDE
            else:
                cor = MATO_AMARELO
            _ponto(s, x, y, cor)


def _pedra(s, cx, ybase, meia_largura, altura):
    """pedrinha roxa (meia elipse) com luz em cima à esquerda"""
    pontos = set()
    for yy in range(altura + 1):
        for xx in range(-meia_largura, meia_largura + 1):
            if (xx / (meia_largura + 0.5)) ** 2 + (yy / (altura + 0.5)) ** 2 <= 1.0:
                pontos.add((xx, yy))
    for xx, yy in pontos:
        borda = any((xx + dx, yy + dy) not in pontos for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if yy == 0 and not borda:
            borda = False
        luz = (-xx / (meia_largura + 0.5)) * 0.5 + (yy / (altura + 0.5)) * 0.8
        if borda and yy > 0:
            cor = PEDRA_CONTORNO
        elif luz > 0.55:
            cor = PEDRA_LUZ
        elif luz > 0.05:
            cor = PEDRA_MEIA
        else:
            cor = PEDRA_SOMBRA
        _ponto(s, cx + xx, ybase - yy, cor)


def _decorar_topo(s, x_ini, x_fim, ybase, rng, folga, densidade_pedra=0.012):
    """espalha capim e pedras ao longo do topo (sem encostar nas pontas)"""
    x = x_ini + rng.randint(1, 4)
    while x < x_fim:
        sorteio = rng.random()
        if sorteio < densidade_pedra * 8 and x_fim - x_ini > 40:
            mw = rng.choice((2, 2, 3, 4))
            if x - mw >= x_ini and x + mw < x_fim:
                _pedra(s, x, ybase, mw, max(1, mw - 1))
                x += mw * 2 + rng.randint(3, 7)
                continue
        _tufo(s, x, ybase, rng, altura_max=folga)
        x += rng.randint(8, 20)


# ---------------------------------------------------------------- chão
def criar_ilha_chao(largura, escala, semente):
    """Chão da Caatinga em pixel art. Devolve (imagem, folga_acima_em_px_do_jogo).

    A imagem deve ser desenhada em (x, y_chao - folga)."""
    larg_arte = max(8, math.ceil(largura / PX_CHAO))
    topo = 6                 # linhas acima do chão (capim e pedras)
    corpo = 15               # linhas de terra (vai até o fim da tela)
    s = pygame.Surface((larg_arte, topo + corpo), pygame.SRCALPHA)
    rng = random.Random(semente)

    for x in range(larg_arte):
        for y in range(corpo):
            if y == 0:
                cor = AMARELO_LUZ if _ruido(x, 1, semente) > 0.18 else OURO
            elif y == 1:
                cor = OURO if _ruido(x, 2, semente) > 0.25 else LARANJA
            elif y == 2:
                cor = LARANJA
            elif y == 3:
                # serrilhado entre o amarelo e a terra (igual ao PNG antigo)
                cor = TERRA_MEDIA if x % 2 == 0 else TERRA_CLARA
            else:
                pos = (y - 4) / (corpo - 5) * (len(DEGRADE_CHAO) - 1)
                cor = _mistura_degrade(pos, x, y, semente)
            s.set_at((x, topo + y), cor)

    # torrões de terra (arcos escuros com um brilho em cima), como no PNG
    for linha in (6, 11):
        cx = rng.randint(2, 5)
        while cx < larg_arte - 2:
            raio = rng.choice((3, 4, 4))
            cy = topo + linha
            idx = min(len(DEGRADE_CHAO) - 1, int((linha - 4) / (corpo - 5) * (len(DEGRADE_CHAO) - 1)) + 2)
            for ang in range(20, 160, 14):
                px_ = cx + round(math.cos(math.radians(ang)) * raio)
                py_ = cy + round(math.sin(math.radians(ang)) * raio * 0.8)
                if topo + 4 <= py_ < topo + corpo:
                    _ponto(s, px_, py_, DEGRADE_CHAO[idx])
            _ponto(s, cx - 1, cy - 1, DEGRADE_CHAO[max(0, idx - 3)])
            _ponto(s, cx, cy - 1, DEGRADE_CHAO[max(0, idx - 3)])
            cx += raio * 2 + rng.randint(0, 3)

    # rachaduras
    for _ in range(max(2, larg_arte // 14)):
        x = rng.randint(2, larg_arte - 3)
        y = topo + rng.randint(5, corpo - 5)
        sentido = rng.choice((-1, 1))
        for _k in range(rng.randint(3, 5)):
            _ponto(s, x, y, TERRA_ESCURA)
            x += sentido if rng.random() < 0.6 else 0
            y += 1

    # pontas: a terra é "cortada", então leva contorno escuro e um canto arredondado
    for y in range(topo + 1, topo + corpo):
        s.set_at((0, y), CONTORNO)
        s.set_at((larg_arte - 1, y), CONTORNO)
        if y > topo + 2:
            cor_lado = DEGRADE_CHAO[min(len(DEGRADE_CHAO) - 1, (y - topo) // 2)]
            _ponto(s, 1, y, cor_lado)
    s.set_at((0, topo), (0, 0, 0, 0))
    s.set_at((larg_arte - 1, topo), (0, 0, 0, 0))
    s.set_at((0, topo + 1), CONTORNO)

    _decorar_topo(s, 2, larg_arte - 2, topo - 1, rng, folga=topo - 1)

    tamanho = (max(1, round(largura * escala)), max(1, round((topo + corpo) * PX_CHAO * escala)))
    return pygame.transform.scale(s, tamanho), topo * PX_CHAO


# ---------------------------------------------------------------- plataforma flutuante
def criar_plataforma(largura, altura, escala, semente):
    """Laje flutuante de terra seca. Devolve (imagem, folga_acima_em_px_do_jogo).

    A imagem deve ser desenhada em (x, y_plataforma - folga)."""
    larg_arte = max(12, round(largura / PX_PLATAFORMA))
    folga = 4                                         # linhas de capim em cima
    corpo = max(8, round((altura + 10) / PX_PLATAFORMA))
    raizes = 4
    alt_arte = folga + corpo + raizes
    s = pygame.Surface((larg_arte, alt_arte), pygame.SRCALPHA)
    rng = random.Random(semente)

    # perfil de baixo: irregular e mais curto nas pontas (parece um pedaço de chão solto)
    fundo = []
    for x in range(larg_arte):
        onda = 0.5 + 0.5 * math.sin(x * 0.45 + semente)
        desvio = round(1.6 * onda + 1.4 * _ruido(x, 7, semente))
        borda = min(x, larg_arte - 1 - x)
        if borda < 3:
            desvio += 3 - borda
        fundo.append(folga + corpo - 1 - desvio)

    for x in range(1, larg_arte - 1):
        base_fundo = fundo[x]
        for y in range(folga, base_fundo + 1):
            d = y - folga
            restante = base_fundo - y
            if (x == 1 or x == larg_arte - 2) and d == 0:
                continue                                  # canto arredondado
            if d == 0:
                cor = AMARELO_LUZ if _ruido(x, 1, semente) > 0.2 else OURO
            elif d == 1:
                cor = OURO if _ruido(x, 2, semente) > 0.3 else LARANJA
            elif d == 2:
                cor = LARANJA
            elif d == 3:
                cor = LARANJA if x % 3 == 0 else TERRA_CLARA     # franjinha de capim seco caindo
            elif restante == 0:
                cor = ROXO
            elif restante == 1:
                cor = TERRA_ESCURA
            elif restante == 2:
                cor = TERRA_MEDIA
            else:
                r = _ruido(x, y, semente)
                cor = TERRA_CLARA if r > 0.8 else (TERRA if r > 0.12 else OCRE)
            s.set_at((x, y), cor)

    # veios e rachaduras da terra
    for x in range(5, larg_arte - 6, 9):
        y = folga + max(5, corpo // 2)
        for k in range(3):
            _ponto(s, x + k, y + (k % 2), TERRA_MEDIA)

    # raízes secas e uma pedrinha pendurada embaixo
    for _ in range(max(1, larg_arte // 18)):
        x = rng.randint(4, larg_arte - 5)
        y0 = fundo[x] + 1
        for k in range(rng.randint(2, raizes)):
            _ponto(s, x, y0 + k, (122, 78, 46) if k % 2 == 0 else (160, 104, 56))

    # contorno escuro em volta do corpo (igual ao galho da Amazônia)
    corpo_pontos = [(x, y) for x in range(larg_arte) for y in range(alt_arte) if s.get_at((x, y)).a > 0]
    marcados = set(corpo_pontos)
    for x, y in corpo_pontos:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < larg_arte and 0 <= ny < alt_arte and (nx, ny) not in marcados:
                s.set_at((nx, ny), CONTORNO)

    # capim e pedrinhas em cima (por último, pra ficarem por cima do contorno)
    _decorar_topo(s, 2, larg_arte - 2, folga - 1, rng, folga=folga + 1, densidade_pedra=0.006)

    tamanho = (max(1, round(largura * escala)), max(1, round(alt_arte * PX_PLATAFORMA * escala)))
    return pygame.transform.scale(s, tamanho), folga * PX_PLATAFORMA


# ---------------------------------------------------------------- calango
PX_CALANGO = 2
LARG_CALANGO = 28
ALT_CALANGO = 11

CALANGO_CORPO = (126, 142, 56)
CALANGO_LUZ = (178, 186, 84)
CALANGO_SOMBRA = (74, 86, 38)
CALANGO_BARRIGA = (230, 210, 134)
CALANGO_LISTRA = (240, 144, 40)
CALANGO_CONTORNO = (38, 28, 30)


def _quadro_calango(fase, parado=False, cabeca_dy=0):
    """desenha um quadro do calango virado pra direita (pé no fim da imagem, menos 1 linha de contorno)"""
    s = pygame.Surface((LARG_CALANGO, ALT_CALANGO), pygame.SRCALPHA)
    chao = ALT_CALANGO - 2
    ang = fase * math.pi / 2

    # patas de trás (mais escuras, mais longe) e da frente
    passo = (-2, 0, 2, 0)[fase % 4] if not parado else 0
    patas = (
        (11, passo, CALANGO_SOMBRA),       # trás, longe
        (19, -passo, CALANGO_SOMBRA),      # frente, longe
        (10, -passo, CALANGO_CORPO),       # trás, perto
        (18, passo, CALANGO_CORPO),        # frente, perto
    )
    for raiz, dx, cor in patas:
        joelho_x = raiz + dx // 2 + 1
        pygame.draw.line(s, cor, (raiz, chao - 2), (joelho_x, chao - 1), 1)
        pygame.draw.line(s, cor, (joelho_x, chao - 1), (raiz + dx + 1, chao), 1)
        _ponto(s, raiz + dx + 2, chao, cor)      # dedinho

    # cauda: comprida e fininha, balançando
    for i in range(0, 13):
        x = 10 - i
        y = 6 + round(math.sin(ang * 1.0 + i * 0.55) * 1.4 * (i / 12.0)) + (1 if i > 7 else 0)
        cor = CALANGO_CORPO if i < 6 else CALANGO_SOMBRA
        _ponto(s, x, y, cor)
        if i < 7:
            _ponto(s, x, y + 1, CALANGO_BARRIGA if i < 3 else cor)
        if i < 4:
            _ponto(s, x, y - 1, CALANGO_CORPO)

    # tronco
    for x in range(9, 20):
        for y in range(4, 8):
            if (x in (9, 19)) and y in (4, 7):
                continue
            if y == 4:
                cor = CALANGO_LISTRA if x % 3 == 0 else CALANGO_LUZ
            elif y == 7:
                cor = CALANGO_BARRIGA
            elif y == 5:
                cor = CALANGO_CORPO
            else:
                cor = CALANGO_CORPO if x % 2 == 0 else CALANGO_SOMBRA
            _ponto(s, x, y, cor)

    # cabeça (pode subir 1 pixel quando ele fica parado "olhando")
    hy = 4 - cabeca_dy
    for x in range(20, 25):
        for y in range(hy, hy + 3):
            if x == 24 and y == hy:
                continue
            _ponto(s, x, y, CALANGO_LUZ if y == hy else CALANGO_CORPO)
    _ponto(s, 25, hy + 1, CALANGO_CORPO)
    _ponto(s, 22, hy + 2, CALANGO_LISTRA)          # papinho alaranjado
    _ponto(s, 23, hy + 2, CALANGO_LISTRA)
    _ponto(s, 22, hy, (255, 240, 116))              # olho
    _ponto(s, 23, hy, CALANGO_CONTORNO)
    if cabeca_dy:
        for y in range(hy + 3, 6):
            _ponto(s, 20, y, CALANGO_CORPO)         # pescoço esticado

    # contorno escuro em volta de tudo
    corpo = [(x, y) for x in range(LARG_CALANGO) for y in range(ALT_CALANGO) if s.get_at((x, y)).a > 0]
    marcados = set(corpo)
    for x, y in corpo:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < LARG_CALANGO and 0 <= ny < ALT_CALANGO and (nx, ny) not in marcados:
                s.set_at((nx, ny), CALANGO_CONTORNO)
    return s


_cacheCalango = {}


def _quadros_calango(escala):
    if escala not in _cacheCalango:
        tamanho = (round(LARG_CALANGO * PX_CALANGO * escala), round(ALT_CALANGO * PX_CALANGO * escala))
        andando = [pygame.transform.scale(_quadro_calango(f), tamanho) for f in range(4)]
        parado = [pygame.transform.scale(_quadro_calango(1, True, d), tamanho) for d in (0, 1)]
        _cacheCalango[escala] = (andando, parado)
    return _cacheCalango[escala]


class Calango:
    """lagartinho que passeia pelo chão. Não machuca: é só pra dar vida à fase.
    Quando o jogador chega perto ele sai correndo pro lado contrário."""

    VELOCIDADE = 34.0
    VELOCIDADE_FUGA = 120.0
    DISTANCIA_FUGA = 130.0

    def __init__(self, x, y_chao, x_min, x_max, semente=0):
        self.x = float(x)
        self.yChao = y_chao
        self.xMin = x_min
        self.xMax = x_max
        self._sorteio = random.Random(semente)
        self.direcao = self._sorteio.choice((-1, 1))
        self.pausa = 0.0
        self.tempo = self._sorteio.uniform(0, 5)
        self.fugindo = False

    def atualizar(self, dt, jogador_x=None):
        self.tempo += dt
        self.fugindo = False
        if jogador_x is not None and abs(jogador_x - self.x) < self.DISTANCIA_FUGA:
            lado = 1 if self.x >= jogador_x else -1
            # só foge se tiver pra onde correr
            if (lado > 0 and self.x < self.xMax - 1) or (lado < 0 and self.x > self.xMin + 1):
                self.fugindo = True
                self.direcao = lado
                self.pausa = 0.0
                self.x += lado * self.VELOCIDADE_FUGA * dt
                self.x = max(self.xMin, min(self.xMax, self.x))
                return
        if self.pausa > 0:
            self.pausa -= dt
            return
        self.x += self.direcao * self.VELOCIDADE * dt
        if self.x <= self.xMin:
            self.x, self.direcao = self.xMin, 1
            self.pausa = self._sorteio.uniform(0.8, 2.0)
        elif self.x >= self.xMax:
            self.x, self.direcao = self.xMax, -1
            self.pausa = self._sorteio.uniform(0.8, 2.0)
        elif self._sorteio.random() < 0.006:
            self.pausa = self._sorteio.uniform(0.6, 1.8)

    def desenhar(self, superficie, escala, deslocamento, camera, largura_tela=960):
        x_tela = self.x - camera
        if x_tela < -60 or x_tela > largura_tela + 60:
            return
        andando, parado = _quadros_calango(escala)
        if self.pausa > 0:
            imagem = parado[int(self.tempo * 1.6) % 2]       #fica levantando a cabeça
        else:
            ritmo = 14.0 if self.fugindo else 7.0
            imagem = andando[int(self.tempo * ritmo) % 4]
        if self.direcao < 0:
            imagem = pygame.transform.flip(imagem, True, False)
            
        px = deslocamento[0] + round((x_tela - LARG_CALANGO * PX_CALANGO / 2) * escala)
        # a última linha da imagem é o contorno: afunda 1 pixel de arte no chão
        py = deslocamento[1] + round((self.yChao + PX_CALANGO) * escala) - imagem.get_height()
        superficie.blit(imagem, (px, py))