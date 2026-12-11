"""
telas.py - fonte pixel, interface (barras de vida e oxigênio, clima), meta da fase
e telas de vitória e derrota.
"""
import math
import random
import pygame

# ----------------------------------------------------------------------
# Fonte pixel 5x7 (maiúsculas, números e acentos do português)
# ----------------------------------------------------------------------
_GLIFOS = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": (".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": ("..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    ":": (".....", "..#..", ".....", ".....", ".....", "..#..", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", "..#.."),
    ",": (".....", ".....", ".....", ".....", ".....", "..#..", ".#..."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
}
_ACENTOS = {"Á": ("A", "agudo"), "À": ("A", "grave"), "Ã": ("A", "til"), "Â": ("A", "circ"),
            "É": ("E", "agudo"), "Ê": ("E", "circ"), "Í": ("I", "agudo"),
            "Ñ": ("N", "til"),
            "Ó": ("O", "agudo"), "Õ": ("O", "til"), "Ô": ("O", "circ"),
            "Ú": ("U", "agudo"), "Ç": ("C", "cedilha")}
# marcas: linhas 0-1 (acima) e 9-10 (abaixo); a letra ocupa as linhas 2 a 8
_MARCAS = {"agudo": ((3, 0), (2, 1)), "grave": ((1, 0), (2, 1)), "circ": ((2, 0), (1, 1), (3, 1)),
           "til": ((1, 0), (2, 0), (4, 0), (0, 1), (2, 1), (3, 1)), "cedilha": ((2, 9), (1, 10), (2, 10))}
ALTURA_FONTE = 11

_cache_texto = {}


def _pixels(texto):
    pts, x = [], 0
    for ch in texto.upper():
        if ch == " ":
            x += 4
            continue
        base, marca = _ACENTOS.get(ch, (ch, None))
        glifo = _GLIFOS.get(base)
        if glifo is None:
            x += 6
            continue
        for j, linha in enumerate(glifo):
            for i, c in enumerate(linha):
                if c == "#":
                    pts.append((x + i, j + 2))
        if marca:
            pts += [(x + mx, my) for mx, my in _MARCAS[marca]]
        x += 6
    return pts, max(0, x - 1)


def largura_texto(texto, escala):
    return _pixels(texto)[1] * escala


def _renderizar(texto, escala, cor, sombra, contorno):
    pts, larg = _pixels(texto)
    surf = pygame.Surface(((larg + 3) * escala, (ALTURA_FONTE + 3) * escala), pygame.SRCALPHA)

    def camada(c, ox, oy):
        for x, y in pts:
            surf.fill(c, ((x + 1 + ox) * escala, (y + 1 + oy) * escala, escala, escala))

    if contorno:
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                camada(contorno, ox, oy)
    if sombra:
        camada(sombra, 1, 1)
    camada(cor, 0, 0)
    return surf


def renderizar_texto(s, escala=2, cor=(255, 255, 255), sombra=(16, 14, 24), contorno=None):
    """Devolve uma superfície em cache com o texto renderizado na fonte pixel."""
    chave = (s, escala, cor, sombra, contorno)
    img = _cache_texto.get(chave)
    if img is None:
        if len(_cache_texto) > 300:
            _cache_texto.clear()
        img = _cache_texto[chave] = _renderizar(s, escala, cor, sombra, contorno)
    return img


def texto(tela, s, x, y, escala=2, cor=(255, 255, 255), sombra=(16, 14, 24), contorno=None, alinhar="esq"):
    """Escreve `s` com a fonte pixel. (x, y) é o canto superior esquerdo do texto
    (ou o centro/direita, conforme `alinhar`). Devolve a largura em pixels."""
    img = renderizar_texto(s, escala, cor, sombra, contorno)
    larg = largura_texto(s, escala)
    if alinhar == "centro":
        x -= larg // 2
    elif alinhar == "dir":
        x -= larg
    tela.blit(img, (x - escala, y - escala))
    return larg


# ----------------------------------------------------------------------
# Interface: barras de vida e oxigênio e indicador de clima
# ----------------------------------------------------------------------
BAIXO = 0.25     # abaixo disso a barra pisca

ICONE_BOLHA = ("..ooooo..", ".obbbbbo.", "obbhhbbbo", "obbhbbbbo", "obbbbbbbo",
               "obbbbbbbo", "obbbbbbbo", ".obbbbbo.", "..ooooo..")
ICONE_CORACAO = (".ooo.ooo.", "orrrorrro", "orhrrrrro", "orrrrrrro", ".orrrrro.",
                 "..orrro..", "...oro...", "....o....")
PAL_BOLHA = {"o": (12, 40, 90), "b": (70, 190, 245), "h": (235, 250, 255)}
PAL_CORACAO = {"o": (70, 8, 20), "r": (226, 52, 66), "h": (255, 170, 176)}


def _icone(tela, grade, paleta, x, y, escala=2):
    for j, linha in enumerate(grade):
        for i, c in enumerate(linha):
            cor = paleta.get(c)
            if cor:
                tela.fill(cor, (x + i * escala, y + j * escala, escala, escala))


def _barra(tela, x, y, fracao, cor, clara, escura, baixo, ms):
    """Barra de 12 segmentos com moldura em relevo; pisca em vermelho quando está baixa."""
    larg, alt = 168, 16
    pisca = baixo and (ms // 140) % 2 == 0
    borda = (206, 40, 44) if pisca else (16, 14, 24)
    tela.fill(borda, (x - 2, y - 2, larg + 4, alt + 4))
    tela.fill((112, 112, 134), (x - 1, y - 1, larg + 2, 1))       # realce em cima e à esquerda
    tela.fill((112, 112, 134), (x - 1, y - 1, 1, alt + 2))
    tela.fill((38, 36, 52), (x, y, larg, alt))                    # fundo
    cheio = int(larg * max(0.0, min(1.0, fracao)))
    if cheio > 0:
        if pisca:
            cor, clara, escura = (255, 196, 56), (255, 240, 170), (214, 120, 24)
        tela.fill(cor, (x, y, cheio, alt))
        tela.fill(clara, (x, y, cheio, 3))
        tela.fill(escura, (x, y + alt - 3, cheio, 3))
    for k in range(1, 12):
        tela.fill((16, 14, 24), (x + k * larg // 12, y, 1, alt))


def _caixa_icone(tela, x, y, grade, paleta, baixo, ms):
    tela.fill((16, 14, 24), (x - 2, y - 2, 28, 28))
    tela.fill((52, 50, 70), (x, y, 24, 24))
    tremor = 1 if (baixo and (ms // 70) % 2 == 0) else 0
    gx = x + (24 - len(grade[0]) * 2) // 2 + tremor
    gy = y + (24 - len(grade) * 2) // 2
    _icone(tela, grade, paleta, gx, gy)


def _icone_clima(tela, nome, x, y):
    """Sol, nuvem ou nuvem com raio em uns 26x22 pixels."""
    if nome == "SECO":
        cx, cy = x + 13, y + 11
        for k in range(8):
            a = k * math.pi / 4
            tela.fill((255, 226, 90), (cx + round(math.cos(a) * 10) - 1, cy + round(math.sin(a) * 10) - 1, 3, 3))
        pygame.draw.circle(tela, (120, 80, 8), (cx, cy), 7)
        pygame.draw.circle(tela, (255, 214, 64), (cx, cy), 6)
        tela.fill((255, 246, 170), (cx - 3, cy - 4, 3, 2))
        return
    tempestade = nome == "TEMPESTADE"
    claro = (122, 128, 150) if tempestade else (214, 222, 238)
    borda = (24, 26, 40)
    for r, (cx, cy) in ((8, (x + 14, y + 8)), (6, (x + 7, y + 11)), (6, (x + 21, y + 11))):
        pygame.draw.circle(tela, borda, (cx, cy), r + 1)
    tela.fill(borda, (x + 6, y + 10, 17, 8))
    for r, (cx, cy) in ((8, (x + 14, y + 8)), (6, (x + 7, y + 11)), (6, (x + 21, y + 11))):
        pygame.draw.circle(tela, claro, (cx, cy), r)
    tela.fill(claro, (x + 7, y + 11, 15, 6))
    if tempestade:
        for px, py, w in ((15, 14, 4), (12, 17, 4), (14, 20, 4)):
            tela.fill((24, 20, 8), (x + px - 1, y + py - 1, w + 2, 5))
        for px, py, w in ((15, 14, 4), (12, 17, 4), (14, 20, 4)):
            tela.fill((255, 226, 70), (x + px, y + py, w, 3))
    else:
        for px in (9, 15, 21):
            tela.fill((120, 175, 245), (x + px, y + 19, 2, 4))


def rotulo_clima(intensidade):
    if intensidade < 0.05:
        return "SECO"
    return "CHUVA" if intensidade < 0.7 else "TEMPESTADE"


def desenhar_hud(tela, status, intensidade_chuva, invencivel=0):
    """Barras de oxigênio e vida (topo esquerdo) e o clima atual (topo direito)."""
    ms = pygame.time.get_ticks()
    o2 = status.oxigenio / 100.0
    vida = status.vida / 100.0

    baixo_o2 = o2 < BAIXO
    _caixa_icone(tela, 12, 10, ICONE_BOLHA, PAL_BOLHA, baixo_o2, ms)
    _barra(tela, 46, 14, o2, (60, 190, 240), (170, 230, 255), (30, 120, 180), baixo_o2, ms)
    texto(tela, "O2", 224, 16, 2, (200, 235, 255))

    baixa_vida = vida < BAIXO
    _caixa_icone(tela, 12, 42, ICONE_CORACAO, PAL_CORACAO, baixa_vida, ms)
    _barra(tela, 46, 46, vida, (214, 52, 62), (250, 134, 138), (150, 24, 40), baixa_vida, ms)
    texto(tela, "VIDA", 224, 48, 2, (255, 205, 205))
    if invencivel > 0 and (invencivel // 4) % 2 == 0:
        tela.fill((255, 255, 255), (46, 46, 168, 2))          # brilho rápido ao levar um golpe

    if baixo_o2 and (ms // 140) % 2 == 0:
        texto(tela, "!", 284, 16, 2, (255, 90, 80))
    if baixa_vida and (ms // 140) % 2 == 0:
        texto(tela, "!", 284 + 12, 48, 2, (255, 90, 80))

    nome = rotulo_clima(intensidade_chuva)
    larg = largura_texto(nome, 2)
    tela.fill((16, 14, 24), (tela.get_width() - larg - 62, 8, larg + 52, 32))
    tela.fill((52, 50, 70), (tela.get_width() - larg - 60, 10, larg + 48, 28))
    _icone_clima(tela, nome, tela.get_width() - larg - 56, 13)
    texto(tela, nome, tela.get_width() - 18, 18, 2, (255, 255, 255), alinhar="dir")


# ----------------------------------------------------------------------
# Meta da fase
# ----------------------------------------------------------------------
class Meta:
    """Bandeira de chegada no fim do mapa. Tocar nela (ou no limite da fase) vence o jogo."""
    def __init__(self, largura_fase, y_chao):
        self.largura_fase = largura_fase
        self.y_chao = y_chao
        self.mastro_x = largura_fase - 50
        self.topo = y_chao - 150
        self.rect = pygame.Rect(self.mastro_x - 16, self.topo, 38, 150)

    def tocou(self, jogador):
        return jogador.right >= self.largura_fase or jogador.colliderect(self.rect)

    def desenhar(self, tela, camera_x, t):
        mx = self.mastro_x - camera_x
        chao = self.y_chao
        if mx < -120 or mx > tela.get_width() + 120:
            return
        # faixa quadriculada de chegada no chão
        for k in range(10):
            for linha in range(2):
                cor = (240, 240, 240) if (k + linha) % 2 == 0 else (24, 22, 30)
                tela.fill(cor, (mx - 40 + k * 8, chao - 8 + linha * 4, 8, 4))
        # mastro, base e bola dourada
        tela.fill((30, 26, 38), (mx - 2, self.topo - 2, 10, chao - self.topo + 2))
        tela.fill((226, 226, 232), (mx, self.topo, 6, chao - self.topo))
        tela.fill((150, 150, 164), (mx + 4, self.topo, 2, chao - self.topo))
        tela.fill((30, 26, 38), (mx - 8, chao - 10, 22, 10))
        tela.fill((128, 118, 108), (mx - 6, chao - 8, 18, 8))
        tela.fill((30, 26, 38), (mx - 2, self.topo - 10, 10, 10))
        tela.fill((255, 214, 64), (mx, self.topo - 8, 6, 6))
        # bandeira quadriculada ondulando para o lado do vento
        for col in range(8):
            ond = round(math.sin(t * 0.12 + col * 0.7) * (1 + col * 0.35))
            for lin in range(5):
                cor = (240, 240, 240) if (col + lin) % 2 == 0 else (24, 22, 30)
                tela.fill(cor, (mx - 6 - col * 5 - 5, self.topo + 4 + lin * 5 + ond, 5, 5))
        # placa "FIM" ao lado do mastro
        tela.fill((40, 26, 12), (mx + 12, chao - 42, 38, 24))
        tela.fill((150, 100, 52), (mx + 14, chao - 40, 34, 20))
        texto(tela, "FIM", mx + 17, chao - 38, 2, (255, 240, 200), (70, 40, 16))
        tela.fill((40, 26, 12), (mx + 28, chao - 18, 6, 18))
        # seta dourada pulando acima do mastro
        pulo = round(math.sin(t * 0.15) * 3)
        for lin in range(4):
            tela.fill((255, 214, 64), (mx + 3 - (3 - lin) * 2, self.topo - 34 + lin * 2 + pulo, 2 + (3 - lin) * 4, 2))
        tela.fill((255, 214, 64), (mx + 1, self.topo - 40 + pulo, 4, 6))


# ----------------------------------------------------------------------
# Telas de vitória e derrota
# ----------------------------------------------------------------------
CORES_VITORIA = [(255, 222, 64), (255, 176, 48), (255, 244, 160), (255, 200, 64)]
CONFETES = [(255, 90, 90), (90, 200, 255), (255, 222, 64), (120, 230, 120), (255, 140, 230)]


class TelaFinal:
    ATRASO = 50   # frames até aceitar ENTER/ESPAÇO (evita pular a tela sem querer)

    def __init__(self, largura, altura):
        self.largura = largura
        self.altura = altura
        self.tipo = None
        self.t = 0
        self.segundos = 0
        self.fundo = None
        self.confete = []
        self.painel = self._criar_painel(600, 236)
        self.linhas = pygame.Surface((largura, altura), pygame.SRCALPHA)
        for y in range(0, altura, 4):
            self.linhas.fill((0, 0, 0, 46), (0, y, largura, 2))

    def _criar_painel(self, w, h):
        p = pygame.Surface((w, h), pygame.SRCALPHA)
        p.fill((8, 8, 24, 224))
        return p

    def iniciar(self, tipo, quadro, segundos):
        self.tipo = tipo
        self.t = 0
        self.segundos = segundos
        self.confete = []
        self.fundo = quadro.copy()
        veu = pygame.Surface(quadro.get_size())
        veu.fill((70, 0, 8) if tipo == "derrota" else (0, 26, 18))
        veu.set_alpha(150)
        self.fundo.blit(veu, (0, 0))

    def pode_reiniciar(self):
        return self.t >= self.ATRASO

    def atualizar(self):
        self.t += 1
        if self.tipo == "vitoria":
            for _ in range(2):
                if len(self.confete) < 140:
                    self.confete.append([random.uniform(0, self.largura), -6, random.uniform(-0.6, 0.6),
                                         random.uniform(1.6, 3.6), random.choice(CONFETES), random.random() * 6])
            vivos = []
            for c in self.confete:
                c[1] += c[3]
                c[0] += c[2] + math.sin(self.t * 0.08 + c[5]) * 0.8
                if c[1] < self.altura + 8:
                    vivos.append(c)
            self.confete = vivos

    def _moldura(self, tela, x, y, w, h, cor):
        tela.fill((16, 14, 24), (x - 4, y - 4, w + 8, 2))
        tela.fill((16, 14, 24), (x - 4, y + h + 2, w + 8, 2))
        tela.fill((16, 14, 24), (x - 4, y - 2, 2, h + 4))
        tela.fill((16, 14, 24), (x + w + 2, y - 2, 2, h + 4))
        tela.fill(cor, (x - 2, y - 2, w + 4, 2))
        tela.fill(cor, (x - 2, y + h, w + 4, 2))
        tela.fill(cor, (x - 2, y, 2, h))
        tela.fill(cor, (x + w, y, 2, h))
        tela.blit(self.painel, (x, y))

    def desenhar(self, tela):
        tela.blit(self.fundo, (0, 0))
        tela.blit(self.linhas, (0, 0))
        vitoria = self.tipo == "vitoria"
        cx = self.largura // 2
        px, py = cx - 300, self.altura // 2 - 118

        if vitoria:
            for x, y, _, _, cor, _ in self.confete:
                tela.fill((16, 14, 24), (int(x) - 1, int(y) - 1, 7, 7))
                tela.fill(cor, (int(x), int(y), 5, 5))

        self._moldura(tela, px, py, 600, 236, (255, 214, 64) if vitoria else (214, 52, 62))

        balanco = round(math.sin(self.t * 0.08) * 2) * 2
        if vitoria:
            cor = CORES_VITORIA[(self.t // 8) % len(CORES_VITORIA)]
            texto(tela, "VITÓRIA!", cx, py + 28 + balanco, 8, cor, (120, 60, 0), (40, 20, 0), "centro")
            texto(tela, "FASE CONCLUÍDA", cx, py + 128, 3, (255, 255, 255), alinhar="centro")
            tempo = f"TEMPO {self.segundos // 60:02d}:{self.segundos % 60:02d}"
            texto(tela, tempo, cx, py + 164, 3, (140, 230, 255), alinhar="centro")
        else:
            tremor = (self.t % 4 - 2) * 2 if self.t < 20 else 0
            texto(tela, "GAME OVER", cx + tremor, py + 28 + balanco, 8, (236, 64, 64), (110, 10, 20), (40, 0, 8), "centro")
            texto(tela, "A ENCHENTE VENCEU", cx, py + 128, 3, (255, 255, 255), alinhar="centro")
            texto(tela, "TENTE DE NOVO", cx, py + 164, 3, (255, 190, 120), alinhar="centro")

        if self.pode_reiniciar():
            if (self.t // 30) % 2 == 0:
                texto(tela, "PRESSIONE ENTER OU ESPAÇO", cx, py + 204, 2, (255, 255, 255), alinhar="centro")
        else:
            texto(tela, "...", cx, py + 204, 2, (150, 150, 170), alinhar="centro")
