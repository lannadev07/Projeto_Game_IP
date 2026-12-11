"""
agua.py - PARTE 2: mecânica central de água.

  Chuva  -> ciclo de chuva (sol > garoa > tempestade > garoa) e gotas
  Agua   -> nível da água, ligado à intensidade da chuva
  Status -> oxigênio e vida
  desenhar_hud -> barras de Oxigênio e Vida
"""
import math
import random
import pygame

FPS = 60

# ----------------------------------------------------------------------
# AJUSTES
# ----------------------------------------------------------------------
# Nível da água = coordenada y da superfície (y MENOR = água MAIS ALTA)
NIVEL_SECO = 420      # sem chuva: logo abaixo dos troncos (que ficam em y=400..418)
NIVEL_MAX = 330       # tempestade: cobre o chão (y=400), os troncos e metade das plataformas de y=320
TAXA_SUBIDA = 0.025   # quão rápido a água sobe quando a chuva engrossa
TAXA_RECUO = 0.010    # quão devagar ela recua quando a chuva para
MARE_AMP = 3          # sobe e desce suave (em pixels), mesmo sem chuva
MARE_VEL = 0.02

# Ciclo de chuva: (nome, intensidade de 0 a 1, (mín, máx) de segundos)
FASES = [
    ("Sol",        0.0,  (6, 9)),
    ("Garoa",      0.35, (5, 7)),
    ("Tempestade", 1.0,  (8, 11)),
    ("Garoa",      0.35, (4, 6)),
]
INTENS_SOBE = 0.008    # por frame: a chuva engrossa em ~2 s
INTENS_DESCE = 0.004   # por frame: a chuva some em ~4 s
GOTAS_POR_FRAME = 8    # na intensidade máxima
MAX_GOTAS = 450

# Física dentro d'água (usada pelo main.py)
AGUA_FATOR_VEL = 0.5          # velocidade horizontal na água = 50%
AGUA_GRAVIDADE = 0.12         # gravidade leve (no ar é 0.5)
AGUA_ATRITO = 0.94            # resistência da água na velocidade vertical
AGUA_QUEDA_MAX = 2.0          # velocidade máxima de queda
AGUA_ATRITO_ENTRADA = 0.80    # freia rápido quem cai de alto na água
NADO_IMPULSO = -4.2           # braçada
NADO_IMPULSO_FUNDO = -6.0     # braçada empurrando o chão
NADO_IMPULSO_SAIDA = -7.5     # braçada com a cabeça já fora: pula para fora d'água
NADO_MIN_APERTO = 8           # frames mínimos entre braçadas apertando o botão
NADO_MIN_SEGURAR = 18         # frames entre braçadas segurando o botão
CABECA_OFFSET = 6             # a "cabeça" é o ponto 6 px abaixo do topo do jogador

# Oxigênio e vida (por frame)
O2_MAX = 100
O2_PERDA = 0.12     # ~14 s submerso até zerar
O2_GANHO = 1.5      # recupera em ~1 s na superfície
VIDA_MAX = 100
VIDA_PERDA = 0.35   # ~5 s sem ar até morrer

# ----------------------------------------------------------------------
# ARTES OFICIAIS (opcional): troque None pelo caminho do PNG
# ----------------------------------------------------------------------
ARTE = {
    "gota": None,         # ex.: "gota.png"
    "icone_o2": None,     # ex.: "icone_bolha.png"  (substitui o texto "O2")
    "icone_vida": None,   # ex.: "icone_coracao.png" (substitui o texto "VIDA")
}
_cache_imagens = {}


def imagem(chave):
    """Devolve a imagem oficial de ARTE[chave], ou None se ainda não existe."""
    caminho = ARTE.get(chave)
    if not caminho:
        return None
    if chave not in _cache_imagens:
        _cache_imagens[chave] = pygame.image.load(caminho).convert_alpha()
    return _cache_imagens[chave]


# ----------------------------------------------------------------------
# Consultas usadas pelo main.py
# ----------------------------------------------------------------------
def na_agua(rect, nivel):
    """Corpo do jogador (centro) abaixo da superfície: vale a física de nado."""
    return rect.centery > nivel


def cabeca_submersa(rect, nivel):
    """Cabeça abaixo da superfície: gasta oxigênio."""
    return rect.top + CABECA_OFFSET > nivel


def impulso_de_nado(rect, nivel, no_fundo):
    """Força da braçada: mais forte empurrando o chão ou saindo da água."""
    if not cabeca_submersa(rect, nivel):
        return NADO_IMPULSO_SAIDA
    if no_fundo:
        return NADO_IMPULSO_FUNDO
    return NADO_IMPULSO


def _frames(faixa):
    return random.randint(faixa[0] * FPS, faixa[1] * FPS)


# ----------------------------------------------------------------------
# Chuva
# ----------------------------------------------------------------------
class Chuva:
    def __init__(self, largura, altura):
        self.largura = largura
        self.altura = altura
        self._escuro = None
        self.reiniciar()

    def reiniciar(self):
        self.indice = 0
        self.timer = _frames(FASES[0][2])
        self.intensidade = 0.0      # 0 = seco, 1 = tempestade (muda suavemente)
        self.gotas = []             # [x, y, velocidade]
        self.respingos = []         # [x, y, vida]

    @property
    def nome(self):
        return FASES[self.indice][0]

    def proxima_fase(self):
        """Passa para a próxima fase da chuva (também usada pela tecla R de teste)."""
        self.indice = (self.indice + 1) % len(FASES)
        self.timer = _frames(FASES[self.indice][2])

    def atualizar(self, nivel_y):
        self.timer -= 1
        if self.timer <= 0:
            self.proxima_fase()

        alvo = FASES[self.indice][1]
        if self.intensidade < alvo:
            self.intensidade = min(alvo, self.intensidade + INTENS_SOBE)
        else:
            self.intensidade = max(alvo, self.intensidade - INTENS_DESCE)

        quantidade = self.intensidade * GOTAS_POR_FRAME
        novas = int(quantidade) + (1 if random.random() < quantidade % 1 else 0)
        for _ in range(novas):
            if len(self.gotas) < MAX_GOTAS:
                self.gotas.append([random.randint(0, self.largura + 140), -8, random.randint(11, 15)])

        vivas = []
        for g in self.gotas:
            g[0] -= 2
            g[1] += g[2]
            if g[1] >= nivel_y:                       # caiu na água
                if random.random() < 0.35 and len(self.respingos) < 60:
                    self.respingos.append([g[0], int(nivel_y), 6])
            elif g[1] < self.altura:
                vivas.append(g)
        self.gotas = vivas

        for r in self.respingos:
            r[2] -= 1
        self.respingos = [r for r in self.respingos if r[2] > 0]

    def desenhar(self, tela):
        """ARTE: gotas (usa ARTE['gota'] se existir) e céu escurecendo na tempestade."""
        if self.intensidade > 0.01:
            if self._escuro is None:
                self._escuro = pygame.Surface(tela.get_size())
                self._escuro.fill((15, 25, 55))
            self._escuro.set_alpha(int(95 * self.intensidade))
            tela.blit(self._escuro, (0, 0))

        gota = imagem("gota")
        for x, y, _ in self.gotas:
            if gota:
                tela.blit(gota, (x, y))
            else:
                tela.fill((175, 210, 255), (x, y, 2, 8))
        for x, y, vida in self.respingos:
            tela.fill((235, 248, 255), (x - 3, y - 2, 2, 2))
            tela.fill((235, 248, 255), (x + 2, y - 2, 2, 2))
            if vida > 3:
                tela.fill((235, 248, 255), (x, y - 4, 2, 2))


# ----------------------------------------------------------------------
# Água
# ----------------------------------------------------------------------
TAM_COLUNA = 8   # a superfície é desenhada em colunas de 8 px (visual pixel art)

COR_RASO = (70, 165, 235, 200)
COR_MEIO = (35, 115, 205, 215)
COR_FUNDO = (20, 80, 160, 225)
COR_TINTA = (30, 110, 200, 70)
COR_ESPUMA = (235, 248, 255, 215)
COR_ESPUMA_2 = (150, 210, 250, 180)


class Agua:
    def __init__(self):
        self._camada = None
        self.reiniciar()

    def reiniciar(self):
        self.t = 0
        self.base = float(NIVEL_SECO)
        self.nivel = float(NIVEL_SECO)   # y da superfície (é o que a física usa)

    def atualizar(self, intensidade_chuva):
        """Chuva mais forte -> alvo mais alto. A água sobe rápido e recua devagar."""
        self.t += 1
        alvo = NIVEL_SECO - (NIVEL_SECO - NIVEL_MAX) * intensidade_chuva
        taxa = TAXA_SUBIDA if alvo < self.base else TAXA_RECUO
        self.base += (alvo - self.base) * taxa
        self.nivel = self.base + math.sin(self.t * MARE_VEL) * MARE_AMP

    def _topos(self, camera_x, largura):
        """y da superfície em cada coluna, em degraus de 2 px (ondinhas)."""
        topos = []
        for i in range(largura // TAM_COLUNA + 1):
            x = i * TAM_COLUNA + camera_x
            onda = math.sin(x * 0.045 + self.t * 0.07) * 2 + math.sin(x * 0.11 - self.t * 0.05)
            topos.append(int(self.nivel) + int(round(onda / 2)) * 2)
        return topos

    def _pegar_camada(self, tamanho):
        if self._camada is None or self._camada.get_size() != tamanho:
            self._camada = pygame.Surface(tamanho, pygame.SRCALPHA)
        self._camada.fill((0, 0, 0, 0))
        return self._camada

    def desenhar_fundo(self, tela, camera_x):
        """ARTE: corpo d'água ATRÁS das plataformas (troque pelo desenho oficial)."""
        largura, altura = tela.get_size()
        camada = self._pegar_camada((largura, altura))
        for i, y in enumerate(self._topos(camera_x, largura)):
            x = i * TAM_COLUNA
            camada.fill(COR_FUNDO, (x, y, TAM_COLUNA, altura - y))
            camada.fill(COR_MEIO, (x, y, TAM_COLUNA, 70))
            camada.fill(COR_RASO, (x, y, TAM_COLUNA, 14))
        tela.blit(camada, (0, 0))

    def desenhar_frente(self, tela, camera_x):
        """ARTE: tinta translúcida na frente de tudo (dá o efeito de estar submerso) + espuma."""
        largura, altura = tela.get_size()
        camada = self._pegar_camada((largura, altura))
        for i, y in enumerate(self._topos(camera_x, largura)):
            x = i * TAM_COLUNA
            camada.fill(COR_TINTA, (x, y, TAM_COLUNA, altura - y))
            camada.fill(COR_ESPUMA, (x, y, TAM_COLUNA, 4))
            camada.fill(COR_ESPUMA_2, (x, y + 4, TAM_COLUNA, 2))
        tela.blit(camada, (0, 0))


# ----------------------------------------------------------------------
# Oxigênio e vida
# ----------------------------------------------------------------------
class Status:
    def __init__(self):
        self.reiniciar()

    def reiniciar(self):
        self.oxigenio = float(O2_MAX)
        self.vida = float(VIDA_MAX)

    def atualizar(self, cabeca_sub):
        """Cabeça submersa: gasta O2; com O2 zerado, gasta vida. Fora d'água: O2 volta rápido.
        Devolve True quando o personagem morre."""
        if cabeca_sub:
            if self.oxigenio > 0:
                self.oxigenio = max(0.0, self.oxigenio - O2_PERDA)
            else:
                self.vida = max(0.0, self.vida - VIDA_PERDA)
        else:
            self.oxigenio = min(float(O2_MAX), self.oxigenio + O2_GANHO)
        return self.vida <= 0

