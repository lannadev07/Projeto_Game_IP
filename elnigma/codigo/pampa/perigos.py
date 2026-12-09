"""
perigos.py - correnteza, galhos e troncos flutuantes, jacarés e troncos rolantes.

O dano sai direto de status.vida (agua.py). Depois de um golpe o personagem
fica invencível por INVENCIVEL_FRAMES e pisca.
"""
import math
import random
import pygame

ESCALA = 3   # tamanho de cada pixel dos sprites na tela

# ----------------------------------------------------------------------
# Ajustes
# ----------------------------------------------------------------------
INVENCIVEL_FRAMES = 60          # ~1 s

DANO_GALHO = 8
DANO_TRONCO_AGUA = 14
DANO_TRONCO_ROLANTE = 12
DANO_JACARE = 25

# Correnteza: empurra quem está dentro d'água (px/frame, soma-se à chuva)
CORRENTEZA_SENTIDO = -1         # -1 = para a esquerda, 1 = para a direita
CORRENTEZA_BASE = 0.7
CORRENTEZA_CHUVA = 0.5

# Galhos e troncos na água: só surgem com a água acima do chão
ENTULHO_NIVEL_MAX = 408
ENTULHO_VEL_BASE = 1.6
ENTULHO_VEL_CHUVA = 1.2
ENTULHO_INTERVALO = (240, 60)   # frames entre um e outro: sem chuva -> tempestade
ENTULHO_MAX = 14

# Jacarés: x do centro de cada um (junto aos buracos com água)
JACARES_X = [1015, 1805, 2515]
ZONA_X = 130            # alcance horizontal da zona de ataque
ZONA_CIMA = 110         # altura da zona acima da superfície
ZONA_BAIXO = 90         # profundidade da zona abaixo da superfície
ALERTA_FRAMES = 20      # a cabeça emerge antes do bote
BOTE_FRAMES = 12
RECUO_FRAMES = 36
RECARGA_FRAMES = 90
BOTE_ALTURA = 62
BOTE_ALCANCE = 34

# Troncos rolantes: (x central, y do topo da plataforma, alcance da patrulha)
TRONCOS_ROLANTES = [(650, 400, 150), (1250, 400, 150), (1590, 400, 110),
                    (2260, 400, 150), (775, 250, 50)]
TRONCO_ROLANTE_VEL = 1.1


def forca_correnteza(intensidade_chuva):
    """Empuxo horizontal (px/frame, com sinal) sobre quem está na água."""
    return CORRENTEZA_SENTIDO * (CORRENTEZA_BASE + CORRENTEZA_CHUVA * intensidade_chuva)


# ----------------------------------------------------------------------
# Sprites em pixel art gerados por código
# ----------------------------------------------------------------------
def _grade(largura, altura, formas):
    """Monta uma grade de caracteres a partir de elipses ('e'), retângulos ('r') e pixels ('p')."""
    g = [["."] * largura for _ in range(altura)]

    def pintar(x, y, c):
        if 0 <= x < largura and 0 <= y < altura:
            g[y][x] = c

    for f in formas:
        if f[0] == "e":
            _, cx, cy, rx, ry, c = f
            for y in range(altura):
                for x in range(largura):
                    if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                        g[y][x] = c
        elif f[0] == "r":
            _, x0, y0, x1, y1, c = f
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    pintar(x, y, c)
        else:
            _, x, y, c = f
            pintar(x, y, c)
    return g


def _acabamento(g, sombras):
    """Luz na borda de cima, sombra na de baixo e contorno de 1 pixel em volta."""
    h, w = len(g), len(g[0])
    base = [linha[:] for linha in g]
    for y in range(h):
        for x in range(w):
            c = g[y][x]
            if c in sombras:
                cima = g[y - 1][x] if y > 0 else "."
                baixo = g[y + 1][x] if y < h - 1 else "."
                if cima == ".":
                    base[y][x] = sombras[c][0]
                elif baixo == ".":
                    base[y][x] = sombras[c][1]
    saida = [["."] * (w + 2) for _ in range(h + 2)]
    for y in range(h):
        for x in range(w):
            saida[y + 1][x + 1] = base[y][x]
    for y in range(h + 2):
        for x in range(w + 2):
            if saida[y][x] != ".":
                continue
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < h + 2 and 0 <= xx < w + 2 and saida[yy][xx] not in (".", "o"):
                    saida[y][x] = "o"
                    break
    return saida


def _superficie(g, paleta):
    h, w = len(g), len(g[0])
    s = pygame.Surface((w * ESCALA, h * ESCALA), pygame.SRCALPHA)
    for y, linha in enumerate(g):
        for x, c in enumerate(linha):
            cor = paleta.get(c)
            if cor:
                s.fill(cor, (x * ESCALA, y * ESCALA, ESCALA, ESCALA))
    return s


def _par(largura, altura, formas, sombras, paleta):
    """Devolve (sprite virado para a direita, sprite espelhado)."""
    s = _superficie(_acabamento(_grade(largura, altura, formas), sombras), paleta)
    return s, pygame.transform.flip(s, True, False)


PAL_JACARE = {"o": (8, 44, 24), "B": (40, 140, 60), "L": (86, 204, 84), "D": (22, 92, 42),
              "w": (226, 226, 188), "m": (150, 40, 52), "W": (246, 246, 232),
              "y": (250, 226, 70), "e": (10, 10, 10)}
PAL_MADEIRA = {"o": (48, 28, 14), "B": (150, 98, 52), "L": (200, 144, 84), "D": (96, 60, 30),
               "k": (66, 40, 20), "R": (218, 180, 120), "r": (172, 130, 78),
               "g": (84, 150, 52), "G": (132, 192, 72)}


def _tronco_rolante(quadro):
    """Tronco visto de lado rolando (4 quadros de rotação com galhos e anéis)."""
    formas = [
        ("e", 4.5, 4.5, 3.6, 3.6, "B"),
        ("e", 4.5, 4.5, 2.5, 2.5, "R"),
        ("p", 4, 4, "k"), ("p", 5, 5, "k"),
    ]
    rotacoes = [
        [("p", 4, 0, "D"), ("p", 5, 0, "g"), ("p", 5, 9, "D"), ("p", 4, 9, "g"),
         ("p", 4, 3, "r"), ("p", 5, 6, "r"), ("p", 3, 5, "r"), ("p", 6, 4, "r")],
        [("p", 8, 1, "D"), ("p", 9, 1, "g"), ("p", 1, 8, "D"), ("p", 0, 8, "g"),
         ("p", 6, 3, "r"), ("p", 3, 6, "r"), ("p", 4, 3, "r"), ("p", 5, 6, "r")],
        [("p", 9, 4, "D"), ("p", 9, 5, "g"), ("p", 0, 5, "D"), ("p", 0, 4, "g"),
         ("p", 6, 4, "r"), ("p", 3, 5, "r"), ("p", 5, 3, "r"), ("p", 4, 6, "r")],
        [("p", 8, 8, "D"), ("p", 8, 9, "g"), ("p", 1, 1, "D"), ("p", 1, 0, "g"),
         ("p", 6, 6, "r"), ("p", 3, 3, "r"), ("p", 3, 5, "r"), ("p", 6, 4, "r")],
    ]
    formas += rotacoes[quadro]
    return _superficie(_acabamento(_grade(10, 10, formas), {"B": ("L", "D")}), PAL_MADEIRA)


def _jacare_bote():
    formas = [
        ("e", 3, 7, 3.5, 1.3, "B"),
        ("e", 9, 6, 8, 3, "B"),
        ("r", 16, 3, 24, 4, "B"), ("r", 21, 2, 25, 3, "B"),
        ("r", 16, 7, 22, 8, "B"), ("r", 14, 8, 20, 9, "B"),
        ("r", 17, 5, 24, 6, "m"),
        ("p", 18, 5, "W"), ("p", 20, 5, "W"), ("p", 22, 5, "W"), ("p", 24, 5, "W"),
        ("p", 19, 6, "W"), ("p", 21, 6, "W"), ("p", 23, 6, "W"),
        ("r", 15, 2, 17, 2, "B"), ("p", 16, 2, "y"),
        ("p", 4, 2, "D"), ("p", 6, 2, "D"), ("p", 8, 2, "D"), ("p", 10, 2, "D"), ("p", 12, 2, "D"),
        ("r", 6, 9, 7, 10, "B"), ("r", 12, 9, 13, 10, "B"),
    ]
    return _par(26, 11, formas, {"B": ("L", "w")}, PAL_JACARE)


def _jacare_olhos():
    formas = [
        ("e", 4, 3, 5, 1.6, "B"),
        ("r", 8, 0, 9, 1, "B"), ("p", 9, 1, "y"),
        ("r", 8, 2, 13, 3, "B"),
        ("r", 12, 1, 13, 2, "B"), ("p", 13, 1, "e"),
        ("p", 1, 1, "D"), ("p", 3, 1, "D"), ("p", 5, 1, "D"),
    ]
    return _par(14, 5, formas, {"B": ("L", "D")}, PAL_JACARE)


def _tronco():
    formas = [
        ("r", 2, 2, 14, 5, "B"),
        ("e", 2, 3.5, 1.6, 2.2, "R"), ("p", 2, 3, "r"), ("p", 2, 4, "r"),
        ("p", 6, 3, "k"), ("p", 7, 3, "k"), ("p", 10, 4, "k"), ("p", 11, 4, "k"), ("p", 13, 3, "k"),
        ("p", 9, 1, "B"), ("p", 9, 0, "B"),
        ("r", 10, 0, 12, 0, "g"), ("p", 11, 1, "g"), ("p", 12, 0, "G"),
    ]
    return _par(15, 6, formas, {"B": ("L", "D")}, PAL_MADEIRA)


def _galho():
    formas = [("p", x, 5 - x // 5, "B") for x in range(17)]
    formas += [("p", 6, 3, "B"), ("p", 7, 2, "B"), ("p", 8, 1, "B"),
               ("p", 12, 2, "B"), ("p", 13, 1, "B"), ("p", 14, 0, "B"),
               ("r", 8, 0, 9, 0, "g"), ("r", 15, 0, 16, 0, "G"),
               ("r", 15, 1, 17, 1, "g"), ("r", 15, 3, 16, 3, "G")]
    return _par(18, 7, formas, {"B": ("L", "D")}, PAL_MADEIRA)


def _sprites():
    return {
        "tronco_rolante": [_tronco_rolante(q) for q in range(4)],
        "bote": _jacare_bote(),
        "olhos": _jacare_olhos(),
        "tronco": _tronco(),
        "galho": _galho(),
    }


# ----------------------------------------------------------------------
# Galhos e troncos flutuantes
# ----------------------------------------------------------------------
class Entulho:
    def __init__(self, tipo, sprite, x, desloc, variacao):
        self.tipo = tipo
        self.sprite = sprite
        self.larg, self.alt = sprite.get_size()
        self.dano = DANO_TRONCO_AGUA if tipo == "tronco" else DANO_GALHO
        self.x = float(x)
        self.y = 0.0
        self.desloc = desloc        # distância abaixo da superfície (negativa = boiando)
        self.variacao = variacao    # cada peça anda numa velocidade um pouco diferente
        self.fase = random.random() * 6.28
        self.t = 0
        self.ativo = True           # ainda pode ferir

    def atualizar(self, lago, chuva):
        self.t += 1
        vel = (ENTULHO_VEL_BASE + ENTULHO_VEL_CHUVA * chuva.intensidade) * self.variacao
        self.x += CORRENTEZA_SENTIDO * vel
        self.y = lago.nivel + self.desloc + math.sin(self.t * 0.08 + self.fase) * 2

    def hit(self):
        mx, topo, base = (4, 8, 2) if self.tipo == "tronco" else (6, 6, 6)
        return pygame.Rect(int(self.x) + mx, int(self.y) + topo,
                           self.larg - 2 * mx, self.alt - topo - base)

    def desenhar(self, tela, camera_x):
        tela.blit(self.sprite, (int(self.x) - camera_x, int(self.y)))


# ----------------------------------------------------------------------
# Jacaré
# ----------------------------------------------------------------------
class Jacare:
    def __init__(self, x, sprites):
        self.x = x
        self.sprites = sprites
        self.reiniciar()

    def reiniciar(self):
        self.estado = "espreita"    # espreita, alerta, bote, recuo
        self.t = 0
        self.recarga = random.randint(40, 100)
        self.sentido = -1
        self.pose = None            # (sprite, x, y, altura visível)
        self.golpe = None

    def _intensidade(self):
        """0 a 1: quanto o jacaré saiu da água durante bote e recuo."""
        if self.estado == "bote":
            p = self.t / BOTE_FRAMES
            return 1 - (1 - p) ** 2
        if self.estado == "recuo":
            return 1 - self.t / RECUO_FRAMES
        return 0.0

    def atualizar(self, jogador, lago):
        sup = int(lago.nivel)

        if self.estado == "espreita":
            self.recarga -= 1
            zona = pygame.Rect(self.x - ZONA_X, sup - ZONA_CIMA, 2 * ZONA_X, ZONA_CIMA + ZONA_BAIXO)
            if self.recarga <= 0 and zona.colliderect(jogador):
                self.sentido = 1 if jogador.centerx > self.x else -1
                self.estado, self.t = "alerta", 0
        else:
            self.t += 1
            if self.estado == "alerta" and self.t >= ALERTA_FRAMES:
                self.estado, self.t = "bote", 0
            elif self.estado == "bote" and self.t >= BOTE_FRAMES:
                self.estado, self.t = "recuo", 0
            elif self.estado == "recuo" and self.t >= RECUO_FRAMES:
                self.estado, self.t = "espreita", 0
                self.recarga = RECARGA_FRAMES

        lado = 0 if self.sentido > 0 else 1
        s = self._intensidade()
        self.golpe = None

        if self.estado in ("bote", "recuo"):
            img = self.sprites["bote"][lado]
            w, h = img.get_size()
            x = self.x + self.sentido * BOTE_ALCANCE * s - w / 2
            y = sup - 10 - BOTE_ALTURA * s
            vis = max(1, min(h, sup - y))
            self.pose = (img, x, y, vis)
            if s > 0.45 and vis > 14:
                self.golpe = pygame.Rect(int(x) + 8, int(y) + 6, w - 16, int(vis) - 10)
        else:
            img = self.sprites["olhos"][lado]
            w, h = img.get_size()
            if self.estado == "alerta":
                vis = 9 + (h - 9) * min(1.0, self.t / ALERTA_FRAMES)
            else:
                vis = 9
            self.pose = (img, self.x - w / 2, sup - vis, vis)

    def desenhar(self, tela, camera_x):
        if self.pose is None:
            return
        img, x, y, vis = self.pose
        tela.blit(img, (int(x) - camera_x, int(y)), (0, 0, img.get_width(), int(vis)))
        if self.estado == "alerta":
            for i in range(3):
                bx = int(self.x) - camera_x + self.sentido * (24 + i * 7)
                by = int(y) - 2 - ((self.t * 2 + i * 5) % 14)
                tela.fill((225, 242, 255), (bx, by, 3, 3))


# ----------------------------------------------------------------------
# Tronco rolante nas plataformas secas
# ----------------------------------------------------------------------
class TroncoRolante:
    def __init__(self, plat, x_centro, alcance, plataformas, sprites):
        self.plat = plat
        self.plataformas = plataformas
        self.quadros = sprites["tronco_rolante"]
        self.larg, self.alt = self.quadros[0].get_size()
        self.x0 = x_centro - self.larg / 2
        self.min_x = max(plat.rect.left, x_centro - alcance - self.larg / 2)
        self.max_x = min(plat.rect.right - self.larg, x_centro + alcance - self.larg / 2)
        self.reiniciar()

    def reiniciar(self):
        self.x = min(max(self.x0, self.min_x), self.max_x)
        self.sentido = -1
        self.anim = random.randint(0, 23)
        self.rect = pygame.Rect(int(self.x), self.plat.rect.top - self.alt, self.larg, self.alt)

    def _bloqueado(self, rect):
        """Bate em outra plataforma sólida (árvore caída, por exemplo)?"""
        for p in self.plataformas:
            if p is not self.plat and p.solida() and rect.colliderect(p.rect):
                return True
        return False

    def atualizar(self):
        self.anim += self.sentido
        x = self.x + self.sentido * TRONCO_ROLANTE_VEL
        if x <= self.min_x or x >= self.max_x:
            x = min(max(x, self.min_x), self.max_x)
            self.sentido = -self.sentido
        teste = pygame.Rect(int(x), self.plat.rect.top - self.alt, self.larg, self.alt)
        if self._bloqueado(teste):
            self.sentido = -self.sentido
        else:
            self.x = x
        self.rect = pygame.Rect(int(self.x), self.plat.rect.top - self.alt, self.larg, self.alt)

    def hit(self):
        r = self.rect
        return pygame.Rect(r.x + 6, r.y + 6, r.width - 12, r.height - 12)

    def desenhar(self, tela, camera_x):
        quadro = self.quadros[(self.anim // 6) % len(self.quadros)]
        tela.blit(quadro, (self.rect.x - camera_x, self.rect.y))


# ----------------------------------------------------------------------
# Conjunto de perigos
# ----------------------------------------------------------------------
class Perigos:
    def __init__(self, plataformas, largura_tela, largura_fase):
        self.largura = largura_tela
        self.largura_fase = largura_fase
        self.sprites = _sprites()
        self.jacares = [Jacare(x, self.sprites) for x in JACARES_X]
        self.troncos = []
        for x, y_topo, alcance in TRONCOS_ROLANTES:
            plat = next((p for p in plataformas
                         if p.tipo == "normal" and p.rect.top == y_topo
                         and p.rect.left <= x <= p.rect.right), None)
            if plat is not None:
                self.troncos.append(TroncoRolante(plat, x, alcance, plataformas, self.sprites))
        self.reiniciar()

    def reiniciar(self):
        self.invencivel = 0
        self.entulho = []
        self.espera = random.randint(60, 120)
        for j in self.jacares:
            j.reiniciar()
        for tr in self.troncos:
            tr.reiniciar()

    def piscando(self):
        """True nos frames em que o personagem fica escondido durante a invencibilidade."""
        return self.invencivel > 0 and (self.invencivel // 4) % 2 == 1

    def _golpe(self, status, dano):
        status.vida = max(0.0, status.vida - dano)
        self.invencivel = INVENCIVEL_FRAMES

    def _surgir_entulho(self, lago, chuva, camera_x):
        self.espera -= 1
        if self.espera > 0:
            return
        seco, forte = ENTULHO_INTERVALO
        self.espera = int(seco + (forte - seco) * chuva.intensidade) + random.randint(0, 40)
        if lago.nivel >= ENTULHO_NIVEL_MAX or len(self.entulho) >= ENTULHO_MAX:
            return
        tipo = "galho" if random.random() < 0.55 else "tronco"
        sprite = self.sprites[tipo][0 if random.random() < 0.5 else 1]
        if CORRENTEZA_SENTIDO < 0:
            x = camera_x + self.largura + random.randint(20, 160)
        else:
            x = camera_x - sprite.get_width() - random.randint(20, 160)
        if random.random() < 0.55:
            desloc = -sprite.get_height() * 0.55     # boiando na superfície
        else:
            desloc = random.randint(14, 40)          # arrastado a meia água
        self.entulho.append(Entulho(tipo, sprite, x, desloc, random.uniform(0.8, 1.2)))

    def atualizar(self, jogador, status, lago, chuva):
        """Move os perigos e aplica dano em status.vida. Devolve True se houve golpe."""
        if self.invencivel > 0:
            self.invencivel -= 1
        camera_x = max(0, min(jogador.centerx - self.largura // 2, self.largura_fase - self.largura))

        self._surgir_entulho(lago, chuva, camera_x)
        for e in self.entulho:
            e.atualizar(lago, chuva)
        self.entulho = [e for e in self.entulho
                        if -300 < e.x - camera_x < self.largura + 300]
        for tr in self.troncos:
            tr.atualizar()
        for j in self.jacares:
            j.atualizar(jogador, lago)

        if self.invencivel > 0:
            return False
        for j in self.jacares:
            if j.golpe is not None and jogador.colliderect(j.golpe):
                self._golpe(status, DANO_JACARE)
                return True
        for e in self.entulho:
            if e.ativo and jogador.colliderect(e.hit()):
                e.ativo = False
                self._golpe(status, e.dano)
                return True
        for tr in self.troncos:
            if jogador.colliderect(tr.hit()):
                self._golpe(status, DANO_TRONCO_ROLANTE)
                return True
        return False

    def desenhar_fundo(self, tela, camera_x):
        """Galhos e troncos flutuantes, atrás das plataformas."""
        for e in self.entulho:
            e.desenhar(tela, camera_x)

    def desenhar_frente(self, tela, camera_x):
        """Troncos rolantes e jacarés, na frente das plataformas e atrás do personagem."""
        for tr in self.troncos:
            tr.desenhar(tela, camera_x)
        for j in self.jacares:
            j.desenhar(tela, camera_x)
