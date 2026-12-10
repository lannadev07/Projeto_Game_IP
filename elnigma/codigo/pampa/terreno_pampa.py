"""plataformas do Pampa desenhadas por código (pixel art), no estilo da Amazônia.

Mesma ideia do chão/galho da Amazônia: desenha numa grade pequena e amplia com
nearest-neighbor. Aqui as cores são as do Pampa (campo verde-dourado, terra
avermelhada, madeira e lama). Este arquivo não depende de nenhum outro do projeto.

    imagem, folga = criar_imagem("tronco", largura, altura, semente)
    tela.blit(imagem, (x, y - folga))

- "normal":     chão (altura >= 36) ou laje flutuante (altura menor)
- "falso":      igual à normal, só que mais clarinha e rachada (pista pro jogador)
- "tronco":     tronco de madeira na horizontal, com os anéis nas pontas
- "encharcado": lama com poças e juncos
- "arvore":     árvore caída em pé, com casca, musgo, raízes e topo quebrado
"""
import math
import random

import pygame

PX_CHAO = 3
PX = 2

CONTORNO = (40, 26, 16)

# grama
GRAMA_LUZ = (170, 214, 90)
GRAMA = (110, 170, 60)
GRAMA_SOMBRA = (62, 120, 48)
GRAMA_SECA = (200, 190, 90)          # pontinhas douradas do capim do Pampa
FALSO_LUZ = (196, 230, 120)
FALSO = (140, 190, 84)

# terra
TERRA = (110, 70, 40)
TERRA_ESCURA = (78, 48, 30)
TERRA_CLARA = (142, 94, 54)
TERRA_FUNDO = (60, 38, 28)

# madeira
CASCA = (98, 62, 34)
CASCA_ESCURA = (62, 38, 22)
CASCA_CLARA = (140, 92, 50)
MADEIRA_MIOLO = (186, 140, 82)
MADEIRA_ANEL = (146, 102, 56)

# lama
LAMA = (85, 65, 45)
LAMA_CLARA = (108, 84, 56)
LAMA_ESCURA = (62, 48, 36)
LAMA_TOPO = (105, 115, 60)
LAMA_TOPO_LUZ = (146, 156, 84)
POCA_BRILHO = (160, 196, 200)
POCA = (104, 140, 150)

MUSGO = (58, 130, 60)
MUSGO_LUZ = (110, 180, 84)


def _ruido(x, y, semente):
    n = (x * 374761393 + y * 668265263 + semente * 982451653) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536.0


def _ponto(s, x, y, cor):
    if 0 <= x < s.get_width() and 0 <= y < s.get_height():
        s.set_at((x, y), cor)


def _contornar(s, cor=CONTORNO):
    """contorno escuro de 1 pixel em volta de tudo que foi desenhado"""
    w, h = s.get_size()
    corpo = [(x, y) for x in range(w) for y in range(h) if s.get_at((x, y)).a > 0]
    marcados = set(corpo)
    for x, y in corpo:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in marcados:
                s.set_at((nx, ny), cor)


def _escalar(s, largura, px):
    """amplia a grade de arte para o tamanho do jogo (largura exata, altura = linhas * px)"""
    return pygame.transform.scale(s, (max(1, largura), max(1, s.get_height() * px)))


# ---------------------------------------------------------------- capim, flores e pedras
def _capim(s, cx, ybase, rng, altura_max):
    seco = rng.random() < 0.35
    n = rng.randint(4, 6)
    for i in range(n):
        dx = i - (n - 1) / 2
        alt = max(2, rng.randint(2, altura_max) - int(abs(dx) * 0.4))
        inclina = dx * 0.5 + rng.uniform(-0.2, 0.2)
        for k in range(alt + 1):
            if k == 0:
                cor = GRAMA_SOMBRA
            elif k >= alt:
                cor = GRAMA_SECA if seco and i % 2 == 0 else GRAMA_LUZ
            else:
                cor = GRAMA
            _ponto(s, round(cx + inclina * k), ybase - k, cor)


def _florzinha(s, cx, ybase, rng):
    cor = rng.choice(((255, 236, 120), (250, 250, 240), (200, 150, 220), (240, 130, 110)))
    _ponto(s, cx, ybase, GRAMA_SOMBRA)
    _ponto(s, cx, ybase - 1, GRAMA)
    _ponto(s, cx, ybase - 2, cor)
    if rng.random() < 0.5:
        _ponto(s, cx - 1, ybase - 2, cor)


def _pedra(s, cx, ybase, meia, alt):
    pontos = {(xx, yy) for yy in range(alt + 1) for xx in range(-meia, meia + 1)
              if (xx / (meia + 0.5)) ** 2 + (yy / (alt + 0.5)) ** 2 <= 1.0}
    for xx, yy in pontos:
        borda = any((xx + dx, yy + dy) not in pontos for dx, dy in ((1, 0), (-1, 0), (0, 1)))
        luz = (-xx / (meia + 0.5)) * 0.5 + (yy / (alt + 0.5)) * 0.8
        cor = (60, 54, 56) if borda and yy > 0 else (186, 180, 170) if luz > 0.55 else (140, 134, 130) if luz > 0.05 else (98, 92, 96)
        _ponto(s, cx + xx, ybase - yy, cor)


def _decorar_topo(s, x_ini, x_fim, ybase, rng, folga, pedras=True, flores=True):
    x = x_ini + rng.randint(1, 4)
    while x < x_fim:
        r = rng.random()
        if pedras and r < 0.07 and x_fim - x_ini > 40 and x - 3 >= x_ini and x + 3 < x_fim:
            mw = rng.choice((2, 2, 3))
            _pedra(s, x, ybase, mw, max(1, mw - 1))
            x += mw * 2 + rng.randint(3, 7)
            continue
        if flores and r > 0.8:
            _florzinha(s, x, ybase, rng)
            x += rng.randint(5, 9)
            continue
        _capim(s, x, ybase, rng, folga)
        x += rng.randint(7, 16)


# ---------------------------------------------------------------- chão e lajes
def _cores_grama(falso):
    return (FALSO_LUZ, FALSO, GRAMA_SOMBRA) if falso else (GRAMA_LUZ, GRAMA, GRAMA_SOMBRA)


def _chao(largura, altura, semente, falso=False):
    larg = max(8, math.ceil(largura / PX_CHAO))
    topo = 5
    corpo = max(6, math.ceil(altura / PX_CHAO))
    s = pygame.Surface((larg, topo + corpo), pygame.SRCALPHA)
    rng = random.Random(semente)
    luz, grama, sombra = _cores_grama(falso)

    for x in range(larg):
        for y in range(corpo):
            if y == 0:
                cor = luz
            elif y == 1:
                cor = grama
            elif y == 2:
                cor = sombra if x % 3 != 0 else TERRA_ESCURA          # franja de grama caindo
            elif y == 3 and x % 3 == 1:
                cor = sombra
            else:
                prof = (y - 3) / max(1, corpo - 4)
                r = _ruido(x, y, semente)
                if (x + y * 5) % 9 == 0:
                    cor = TERRA_ESCURA
                elif (x * 3 + y) % 11 == 0:
                    cor = TERRA_CLARA
                elif prof > 0.6 and r > 0.45:
                    cor = TERRA_ESCURA
                else:
                    cor = TERRA
                if prof > 0.85 and r > 0.3:
                    cor = TERRA_FUNDO
            s.set_at((x, topo + y), cor)

    # pedregulhos e raízes enterrados
    for _ in range(max(1, larg // 12)):
        x = rng.randint(3, larg - 4)
        y = topo + rng.randint(5, max(5, corpo - 3))
        for dx, dy, c in ((0, 0, TERRA_CLARA), (1, 0, TERRA_CLARA), (0, 1, TERRA_ESCURA), (1, 1, TERRA_ESCURA)):
            _ponto(s, x + dx, y + dy, c)
    if falso:                                                         # rachaduras: pista de que é falso
        for x in range(4, larg - 4, 9):
            y = topo + 3
            for k in range(5):
                _ponto(s, x + (k % 2), y + k, TERRA_FUNDO)

    # pontas cortadas com contorno
    for y in range(topo + 1, topo + corpo):
        s.set_at((0, y), CONTORNO)
        s.set_at((larg - 1, y), CONTORNO)
    s.set_at((0, topo), (0, 0, 0, 0))
    s.set_at((larg - 1, topo), (0, 0, 0, 0))
    s.set_at((0, topo + 1), CONTORNO)

    _decorar_topo(s, 2, larg - 2, topo - 1, rng, folga=topo - 1, pedras=not falso, flores=not falso)
    return _escalar(s, largura, PX_CHAO), topo * PX_CHAO


def _laje(largura, altura, semente, falso=False):
    larg = max(12, round(largura / PX))
    folga = 4
    corpo = max(8, round((altura + 10) / PX))
    raizes = 4
    alt_arte = folga + corpo + raizes
    s = pygame.Surface((larg, alt_arte), pygame.SRCALPHA)
    rng = random.Random(semente)
    luz, grama, sombra = _cores_grama(falso)

    fundo = []
    for x in range(larg):
        onda = 0.5 + 0.5 * math.sin(x * 0.45 + semente)
        desvio = round(1.6 * onda + 1.4 * _ruido(x, 7, semente))
        borda = min(x, larg - 1 - x)
        if borda < 3:
            desvio += 3 - borda
        fundo.append(folga + corpo - 1 - desvio)

    for x in range(1, larg - 1):
        for y in range(folga, fundo[x] + 1):
            d = y - folga
            rest = fundo[x] - y
            if (x == 1 or x == larg - 2) and d == 0:
                continue
            if d == 0:
                cor = luz
            elif d == 1:
                cor = grama
            elif d == 2:
                cor = sombra if x % 3 != 0 else TERRA_ESCURA
            elif d == 3 and x % 3 == 1:
                cor = sombra
            elif rest == 0:
                cor = TERRA_FUNDO
            elif rest == 1:
                cor = TERRA_ESCURA
            elif (x + y * 5) % 9 == 0:
                cor = TERRA_ESCURA
            elif (x * 3 + y) % 11 == 0:
                cor = TERRA_CLARA
            else:
                cor = TERRA
            s.set_at((x, y), cor)

    if falso:
        for x in range(5, larg - 6, 8):
            for k in range(4):
                _ponto(s, x + (k % 2), folga + 3 + k, TERRA_FUNDO)

    for _ in range(max(1, larg // 18)):                              # raízes penduradas
        x = rng.randint(4, larg - 5)
        for k in range(rng.randint(2, raizes)):
            _ponto(s, x, fundo[x] + 1 + k, CASCA if k % 2 == 0 else CASCA_CLARA)

    _contornar(s)
    _decorar_topo(s, 2, larg - 2, folga - 1, rng, folga=folga + 1, pedras=False, flores=not falso)
    return _escalar(s, largura, PX), folga * PX


# ---------------------------------------------------------------- tronco horizontal
def _tronco(largura, altura, semente):
    larg = max(12, round(largura / PX))
    alt = max(6, round(altura / PX))
    margem = 1
    s = pygame.Surface((larg, alt + margem * 2), pygame.SRCALPHA)
    pygame.draw.rect(s, CASCA, (1, margem + 1, larg - 2, alt - 1), border_radius=3)
    pygame.draw.rect(s, CASCA_CLARA, (3, margem + 1, larg - 6, 1))          # luz em cima
    pygame.draw.rect(s, CASCA_ESCURA, (3, margem + alt - 2, larg - 6, 1))   # sombra embaixo

    # nós e veios da casca
    for x in range(5, larg - 6):
        r = _ruido(x, 3, semente)
        if r > 0.82:
            y = margem + 2 + int(_ruido(x, 5, semente) * (alt - 5))
            _ponto(s, x, y, CASCA_ESCURA)
            _ponto(s, x + 1, y, CASCA_ESCURA)
            _ponto(s, x + 2, y, CASCA_ESCURA)
    # musguinho em cima
    for x in range(4, larg - 4):
        if _ruido(x, 9, semente) > 0.72:
            _ponto(s, x, margem, MUSGO)
            _ponto(s, x, margem + 1, MUSGO_LUZ if x % 2 else MUSGO)

    # pontas cortadas: miolo claro com anéis de crescimento
    for lado in (0, 1):
        cx = 3 if lado == 0 else larg - 4
        cy = margem + alt // 2 + 0
        pygame.draw.ellipse(s, MADEIRA_MIOLO, (cx - 2, margem + 1, 5, alt - 1))
        pygame.draw.ellipse(s, MADEIRA_ANEL, (cx - 1, margem + 2, 3, max(1, alt - 3)), 1)
        _ponto(s, cx, cy, MADEIRA_ANEL)

    _contornar(s)
    return _escalar(s, largura, PX), margem * PX


# ---------------------------------------------------------------- solo encharcado
def _encharcado(largura, altura, semente):
    larg = max(12, round(largura / PX))
    corpo = max(6, round(altura / PX))
    folga = 4
    s = pygame.Surface((larg, folga + corpo + 2), pygame.SRCALPHA)
    rng = random.Random(semente)

    fundo = []
    for x in range(larg):
        borda = min(x, larg - 1 - x)
        desvio = round(1.6 * _ruido(x, 2, semente)) + (2 if borda < 2 else 0)
        fundo.append(folga + corpo - 1 - desvio + (1 if _ruido(x, 4, semente) > 0.85 else 0))

    for x in range(1, larg - 1):
        for y in range(folga, fundo[x] + 1):
            d = y - folga
            rest = fundo[x] - y
            if d == 0:
                cor = LAMA_TOPO_LUZ if _ruido(x, 1, semente) > 0.55 else LAMA_TOPO
            elif d == 1:
                cor = LAMA_TOPO if x % 2 == 0 else LAMA
            elif rest == 0:
                cor = LAMA_ESCURA
            else:
                r = _ruido(x, y, semente)
                cor = LAMA_CLARA if r > 0.82 else (LAMA_ESCURA if r < 0.1 else LAMA)
            s.set_at((x, y), cor)

    # poças brilhando
    for _ in range(max(1, larg // 10)):
        x = rng.randint(3, larg - 6)
        y = folga + rng.randint(2, max(2, corpo - 4))
        for k in range(3):
            _ponto(s, x + k, y, POCA)
        _ponto(s, x + 1, y, POCA_BRILHO)
    _contornar(s)

    # juncos (por cima do contorno)
    for x in range(3, larg - 3, rng.randint(6, 9)):
        for k in range(rng.randint(3, 4)):
            _ponto(s, x, folga - 1 - k, GRAMA if k % 2 == 0 else GRAMA_LUZ)
        _ponto(s, x + 1, folga - 2, GRAMA_SOMBRA)
    return _escalar(s, largura, PX), folga * PX


# ---------------------------------------------------------------- árvore caída (obstáculo alto)
def _arvore(largura, altura, semente):
    larg = max(14, round(largura / PX))
    alt = max(20, round(altura / PX))
    folga = 3
    s = pygame.Surface((larg, alt + folga), pygame.SRCALPHA)
    cx = larg / 2.0
    rng = random.Random(semente)

    # topo quebrado (dentes de serra)
    topo = [folga + int(3 * abs(math.sin(x * 0.9 + semente))) + (1 if _ruido(x, 1, semente) > 0.6 else 0)
            for x in range(larg)]

    for y in range(folga, alt + folga):
        base = y - (alt + folga - 14)
        meia = larg / 2.0 - 2.5 + (max(0, base) * 0.22)       # abre nas raízes
        meia = min(meia, larg / 2.0 - 0.5)
        for x in range(larg):
            dx = x + 0.5 - cx
            if abs(dx) > meia or y < topo[x]:
                continue
            lado = dx / meia
            if y < topo[x] + 2:
                cor = MADEIRA_MIOLO if y == topo[x] else MADEIRA_ANEL        # corte do tronco
            elif lado < -0.45:
                cor = CASCA_CLARA
            elif lado > 0.5:
                cor = CASCA_ESCURA
            else:
                cor = CASCA
            # sulcos verticais da casca
            if y >= topo[x] + 2 and _ruido(x, y // 5, semente) > 0.74:
                cor = CASCA_ESCURA if lado < 0.3 else (40, 26, 16)
            s.set_at((x, y), cor)

    # nós da madeira
    for _ in range(3):
        x = rng.randint(int(cx) - 4, int(cx) + 3)
        y = rng.randint(folga + 12, alt - 18)
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (-1, 1), (2, 1)):
            _ponto(s, x + dx, y + dy, CASCA_ESCURA)
        _ponto(s, x, y - 1, CASCA_CLARA)

    # musgo subindo pelo lado esquerdo
    for y in range(folga + 8, alt + folga):
        if y > alt - 22 or _ruido(0, y, semente) > 0.7:
            for x in range(larg):
                if s.get_at((x, y)).a > 0:
                    if _ruido(x, y, semente) > 0.35:
                        s.set_at((x, y), MUSGO_LUZ if _ruido(y, x, semente) > 0.7 else MUSGO)
                    break

    _contornar(s)
    return _escalar(s, largura, PX), folga * PX


_cache = {}


def criar_imagem(tipo, largura, altura, semente=0):
    """devolve (imagem, folga). Desenhe a imagem em (x, y - folga). Fica em cache."""
    chave = (tipo, largura, altura, semente)
    if chave not in _cache:
        if tipo == "tronco":
            _cache[chave] = _tronco(largura, altura, semente)
        elif tipo == "encharcado":
            _cache[chave] = _encharcado(largura, altura, semente)
        elif tipo == "arvore":
            _cache[chave] = _arvore(largura, altura, semente)
        else:
            falso = tipo == "falso"
            if altura >= 36:
                _cache[chave] = _chao(largura, altura, semente, falso)
            else:
                _cache[chave] = _laje(largura, altura, semente, falso)
    return _cache[chave]