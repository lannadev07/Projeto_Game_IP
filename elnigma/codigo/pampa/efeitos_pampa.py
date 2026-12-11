"""
efeitos.py - chuva com vento, escuridão da tempestade e relâmpagos.

Lê a intensidade do ciclo de chuva de agua.py (0 = seco, ~0.35 = chuva moderada,
1 = tempestade) e cuida só do visual: gotas inclinadas, véu escuro com um raio de
visão em volta do personagem e clarões.
"""
import math
import random
import pygame

# Vento: as gotas caem inclinadas para este lado (-1 = esquerda)
VENTO_SENTIDO = -1

# Chuva
TAXA_GOTAS = 15            # gotas por frame na tempestade
SOLO_MAX = 398             # y onde as gotas batem quando a água está baixa
LIMIAR_TEMPESTADE = 0.45   # intensidade a partir da qual a tela começa a escurecer

# Escuridão da tempestade
ESCURO_ALPHA = 120         # opacidade nas bordas na tempestade total (sem esconder o cenário)
RAIOS_LUZ = [220, 250, 285, 320, 360, 405, 450, 500]   # raios de visão pré-calculados
ANEIS_LUZ = 22             # faixas do degradê (aspecto pixel art)

# Relâmpagos (só na tempestade forte)
LIMIAR_RAIO = 0.55
RAIO_INTERVALO = (150, 420)    # frames entre relâmpagos
TROVAO_ATRASO = (15, 60)       # frames entre o clarão e o som
PADRAO_CLARAO = (1.0, 1.0, 1.0, 0.25, 0.25, 0.25, 0.9, 0.9, 0.6, 0.45, 0.3, 0.2)

COR_GOTA = {1.0: (210, 230, 255), 0.8: (165, 195, 240), 0.55: (120, 155, 210)}


class Clima:
    def __init__(self, largura, altura):
        self.largura = largura
        self.altura = altura
        self._tinta = None
        self._sombra = None
        self._brilho = None
        self._luzes = {}
        self.reiniciar()

    def reiniciar(self):
        self.t = 0
        self.gotas = []          # [x, y, velocidade, profundidade, y_final]
        self.respingos = []      # [x, y, vida]
        self.vento = VENTO_SENTIDO * 0.1
        self.intensidade = 0.0   # intensidade da chuva (agua.Chuva)
        self.tempestade = 0.0    # 0 a 1: quanto a tempestade já tomou conta
        self.flash = 0.0
        self.flash_t = 99
        self.raio = None
        self.prox_raio = 90
        self.trovao_em = -1
        self._trovao = False
        self._forte = False

    # ------------------------------------------------------------------
    # Atualização
    # ------------------------------------------------------------------
    def atualizar(self, intensidade, nivel_y):
        self.t += 1
        self.intensidade = i = intensidade
        self.tempestade = min(1.0, max(0.0, (i - LIMIAR_TEMPESTADE) / (1 - LIMIAR_TEMPESTADE)))

        # vento: base cresce com a chuva e ganha rajadas
        rajada = 0.12 * math.sin(self.t * 0.013) + 0.08 * math.sin(self.t * 0.047 + 1.3)
        self.vento = VENTO_SENTIDO * (0.10 + 0.50 * i + rajada * i * 2)

        self._gotas(i, nivel_y)
        self._relampago()

    def _gotas(self, i, nivel_y):
        solo = min(nivel_y, SOLO_MAX)
        taxa = TAXA_GOTAS * i ** 1.5 if i > 0.02 else 0.0
        novas = int(taxa) + (1 if random.random() < taxa % 1 else 0)
        vbase = 9 + 14 * i
        folga = abs(self.vento) * self.altura + 40
        esq = -40 - (folga if self.vento > 0 else 0)
        dir_ = self.largura + 40 + (folga if self.vento < 0 else 0)
        for _ in range(novas):
            prof = random.choice((0.55, 0.8, 1.0, 1.0))
            y_fim = solo if prof == 1.0 else solo - random.randint(30, 90)
            self.gotas.append([random.uniform(esq, dir_), random.uniform(-30, 0),
                               vbase * prof, prof, y_fim])

        vivas = []
        vento = self.vento
        for g in self.gotas:
            g[1] += g[2]
            g[0] += vento * g[2]
            if g[1] >= g[4]:
                if g[3] == 1.0 and g[4] == solo and random.random() < 0.4 and len(self.respingos) < 80:
                    self.respingos.append([g[0], g[4], 8])
            else:
                vivas.append(g)
        self.gotas = vivas

        for r in self.respingos:
            r[2] -= 1
        self.respingos = [r for r in self.respingos if r[2] > 0]

    def _relampago(self):
        forte = self.tempestade > LIMIAR_RAIO
        if forte:
            if not self._forte:
                self.prox_raio = random.randint(50, 120)   # primeiro clarão logo ao entrar
            self.prox_raio -= 1
            if self.prox_raio <= 0:
                self.flash_t = 0
                self.prox_raio = random.randint(*RAIO_INTERVALO)
                self.raio = self._gerar_raio()
                self.trovao_em = random.randint(*TROVAO_ATRASO)
        self._forte = forte

        if self.flash_t < len(PADRAO_CLARAO):
            self.flash = PADRAO_CLARAO[self.flash_t]
            self.flash_t += 1
        else:
            self.flash *= 0.85
            if self.flash < 0.02:
                self.flash = 0.0

        if self.trovao_em > 0:
            self.trovao_em -= 1
            if self.trovao_em == 0:
                self._trovao = True

    def _gerar_raio(self):
        x = random.randint(80, self.largura - 80)
        y = 0
        fim = random.randint(190, 300)
        pts = [(x, y)]
        while y < fim:
            y += random.randint(16, 34)
            x += random.randint(-24, 24)
            pts.append((x, y))
        return pts

    def trovao(self):
        """True uma única vez quando o som do trovão deve tocar."""
        if self._trovao:
            self._trovao = False
            return True
        return False

    # ------------------------------------------------------------------
    # Desenho
    # ------------------------------------------------------------------
    def desenhar_chuva(self, tela):
        """Tom acinzentado do céu, gotas inclinadas e respingos na água."""
        intensidade = self.intensidade
        if intensidade > 0.03:
            if self._tinta is None or self._tinta.get_size() != tela.get_size():
                self._tinta = pygame.Surface(tela.get_size(), pygame.SRCALPHA)
            alfa = int(24 * min(1.0, intensidade / 0.5))
            self._tinta.fill((70, 90, 125, alfa))
            tela.blit(self._tinta, (0, 0))

        vento = self.vento
        forte = intensidade > 0.6
        for x, y, v, prof, _ in self.gotas:
            comp = (3 + 9 * intensidade) * prof
            cauda = (x - vento * comp, y - comp)
            pygame.draw.line(tela, COR_GOTA[prof], (int(cauda[0]), int(cauda[1])),
                             (int(x), int(y)), 2 if (forte and prof == 1.0) else 1)

        for x, y, vida in self.respingos:
            est = 8 - vida
            x, y = int(x), int(y)
            tela.fill((235, 248, 255), (x - 1 - est // 2, y - 2, 2, 2))
            tela.fill((235, 248, 255), (x + 1 + est // 2, y - 2, 2, 2))
            if est < 5:
                tela.fill((235, 248, 255), (x, y - 3 - est // 2, 2, 2))

    def _luz(self, raio):
        """Máscara de visão (degradê em faixas) mais próxima do raio pedido."""
        r = min(RAIOS_LUZ, key=lambda v: abs(v - raio))
        if r not in self._luzes:
            s = pygame.Surface((2 * r, 2 * r), pygame.SRCALPHA)
            for k in range(ANEIS_LUZ):
                rr = int(r * (1 - k / ANEIS_LUZ))
                a = min(255, int(255 * (k + 1) / (ANEIS_LUZ * 0.55)))
                pygame.draw.circle(s, (0, 0, 0, a), (r, r), rr)
            self._luzes[r] = s
        return self._luzes[r]

    def desenhar_escuridao(self, tela, centro):
        """Véu escuro com raio de visão em volta de `centro` (o personagem) e clarões."""
        k = self.tempestade
        flash = self.flash
        tamanho = tela.get_size()

        if k > 0.01:
            if self._sombra is None:
                self._sombra = pygame.Surface(tamanho, pygame.SRCALPHA)
            alfa = int(ESCURO_ALPHA * k * (1 - 0.85 * flash))
            self._sombra.fill((3, 6, 20, alfa))
            raio = RAIOS_LUZ[-1] - (RAIOS_LUZ[-1] - RAIOS_LUZ[0]) * k
            luz = self._luz(raio)
            self._sombra.blit(luz, (int(centro[0]) - luz.get_width() // 2,
                                    int(centro[1]) - luz.get_height() // 2),
                              special_flags=pygame.BLEND_RGBA_SUB)
            tela.blit(self._sombra, (0, 0))

        if flash > 0.02:
            if self._brilho is None:
                self._brilho = pygame.Surface(tamanho)
                self._brilho.fill((225, 235, 255))
            self._brilho.set_alpha(int(150 * flash))
            tela.blit(self._brilho, (0, 0))

        if self.raio is not None and self.flash_t < 10:
            pts = [(int(x), int(y)) for x, y in self.raio]
            for a, b in zip(pts, pts[1:]):
                pygame.draw.line(tela, (170, 195, 255), a, b, 6)
            for a, b in zip(pts, pts[1:]):
                pygame.draw.line(tela, (255, 255, 235), a, b, 2)
