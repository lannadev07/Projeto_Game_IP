import math
import random

import pygame

# A camada de fundo é desenhada em 320x180 e ampliada 3x (mesma grade da Amazônia),
# então os pixels dos efeitos ficam "grandes" e combinam com pixel art.
LARGURA_PX = 320
ALTURA_PX = 180
LARGURA_JOGO = 960
ALTURA_JOGO = 540


ALTURA_HORIZONTE = 150      # y (na grade 320x180) onde o calor "treme", logo acima do chão
NUVENS_ATIVAS = True        
QUANTIDADE_NUVENS = 5
QUANTIDADE_POEIRA = 46
PARALLAX_NUVENS = 0.25      # 0 = grudada na tela, 1 = anda junto com o chão
PARALLAX_AVES = 0.45


def _ponto(camada, x, y, cor):
    if 0 <= x < LARGURA_PX and 0 <= y < ALTURA_PX:
        camada.set_at((x, y), cor)


def _criarSurfaceNuvem(largura, sorteio):
    """nuvem pronta (desenhada uma vez só) no mesmo estilo das nuvens do fundo:
    pixels em degraus, topo fofinho, luz em cima e sombra azulada embaixo"""
    altura = max(12, int(largura * 0.8))
    superficie = pygame.Surface((largura, altura), pygame.SRCALPHA)
    luz = (232, 242, 255)
    corpo = (200, 224, 248)
    meio = (176, 214, 248)
    sombra = (160, 208, 248)
    base = (146, 198, 240)

    chao = altura - 3                         # linha plana de baixo da nuvem
    # bolas de tamanhos diferentes formam o topo fofo (a do meio é a maior)
    bolhas = sorteio.randint(3, 5)
    cx0 = largura * 0.2
    passo = largura * 0.6 / max(1, bolhas - 1)
    topo = [chao + 1] * largura
    for i in range(bolhas):
        centro = cx0 + passo * i
        meio_pos = abs(i - (bolhas - 1) / 2) / max(1.0, (bolhas - 1) / 2)
        raio = (altura * 0.62) * (1.0 - 0.5 * meio_pos) * sorteio.uniform(0.8, 1.05)
        raio = min(raio, largura * 0.3)
        for x in range(largura):
            dx = x - centro
            if abs(dx) < raio:
                y = chao - math.sqrt(raio * raio - dx * dx) * 0.95
                topo[x] = min(topo[x], int(y))
    # pontinhas finas nas laterais, como a nuvem do fundo que se espalha no chão
    for x in range(largura):
        borda = min(x, largura - 1 - x)
        if topo[x] > chao and borda < largura * 0.18:
            topo[x] = chao - (1 if borda > 2 else 0)

    for x in range(largura):
        if topo[x] > chao:
            continue
        for y in range(topo[x], chao + 1):
            fundo_dist = chao - y
            prof = y - topo[x]
            if prof <= 1:
                cor = luz
            elif fundo_dist <= 0:
                cor = base
            elif fundo_dist <= 2 + (x // 3) % 2:
                cor = sombra
            elif fundo_dist <= 4 + (x // 4) % 2:
                cor = meio
            else:
                cor = corpo
            superficie.set_at((x, y), (*cor, 255))
    return superficie


class _Nuvem:
    """nuvem que anda devagar e dá a volta"""

    def __init__(self, x, y, velocidade, superficie):
        self.x = float(x)
        self.y = y
        self.velocidade = velocidade
        self.superficie = superficie

    def atualizar(self, dt):
        self.x += self.velocidade * dt

    def desenhar(self, camada, camera):
        largura = self.superficie.get_width()
        periodo = LARGURA_PX + 2 * largura
        x = (self.x - camera * PARALLAX_NUVENS / 3) % periodo - largura
        camada.blit(self.superficie, (round(x), self.y))


class _Ave:
    """urubu planando (asas quase sempre abertas) ou asa-branca batendo as asas rápido"""

    ESPECIES = {
        "urubu": {"cor": (36, 26, 24, 255), "ponta": (36, 26, 24, 255), "envergadura": 6, "batida": 0.35, "grossa": True},
        "asabranca": {"cor": (250, 246, 236, 255), "ponta": (70, 52, 44, 255), "envergadura": 3, "batida": 8.0, "grossa": False},
    }

    def __init__(self, x, y, velocidade, especie, fase):
        self.x = float(x)
        self.yBase = float(y)
        self.velocidade = velocidade
        self.especie = especie
        self.fase = fase

    def atualizar(self, dt):
        self.x += self.velocidade * dt

    def desenhar(self, camada, tempo, camera):
        dados = self.ESPECIES[self.especie]
        periodo = LARGURA_PX + 40
        px = round((self.x - camera * PARALLAX_AVES / 3) % periodo - 20)
        py = round(self.yBase + math.sin(tempo * 0.9 + self.fase) * 5)
        s = dados["envergadura"]

        if self.especie == "urubu":
            ciclo = (tempo * dados["batida"] + self.fase) % 1.0
            pose = 0 if ciclo < 0.65 else (1 if ciclo < 0.82 else 2)
        else:
            pose = 1 if int(tempo * dados["batida"] + self.fase * 3) % 2 == 0 else 2
        pontaY = {0: 1, 1: -2, 2: 3}[pose]       # planando / asa pra cima / asa pra baixo

        for dy in ((0, 1) if dados["grossa"] else (0,)):
            pygame.draw.line(camada, dados["cor"], (px - s, py + pontaY + dy), (px, py + dy), 1)
            pygame.draw.line(camada, dados["cor"], (px, py + dy), (px + s, py + pontaY + dy), 1)
        _ponto(camada, px - s, py + pontaY, dados["ponta"])
        _ponto(camada, px + s, py + pontaY, dados["ponta"])


class _Graozinho:
    """grão de poeira/areia levado pelo vento (desenhado direto na tela, por cima do cenário)"""

    CORES = ((222, 190, 130), (240, 215, 160), (190, 150, 100), (250, 232, 190))

    def __init__(self, x, y, tamanho, fator, velocidade, fase, cor):
        self.x = float(x)
        self.yBase = float(y)
        self.tamanho = tamanho
        self.fator = fator          # < 1 parece longe, > 1 parece perto (anda mais que o chão)
        self.velocidade = velocidade
        self.fase = fase
        self.cor = cor

    def atualizar(self, dt, rajada):
        self.x += self.velocidade * rajada * dt

    def desenhar(self, superficie, escala, deslocamento, camera, tempo, rajada):
        sx = (self.x - camera * self.fator) % (LARGURA_JOGO + 60) - 30
        if not 0 <= sx < LARGURA_JOGO:
            return
        sy = self.yBase + math.sin(tempo * 2.0 + self.fase) * 5
        largura = max(1, round(self.tamanho * escala * (1 + (rajada - 1) * 0.8)))   # estica na rajada
        altura = max(1, round(self.tamanho * escala))
        superficie.fill(self.cor, (deslocamento[0] + round(sx * escala),
                                   deslocamento[1] + round(sy * escala), largura, altura))


class CenarioCaatinga:
    """fundo animado da Caatinga: nuvens, urubus e asa-brancas voando, calor tremendo
    perto do chão e poeira levada pelo vento (com rajadas de tempos em tempos)."""

    def __init__(self):
        self.tempo = 0.0
        self._sorteio = random.Random(404)
        self._camada = pygame.Surface((LARGURA_PX, ALTURA_PX), pygame.SRCALPHA)
        self._escalaCache = None
        self._superficieEscalada = None

        self.nuvens = []
        for i in range(QUANTIDADE_NUVENS):
            largura = self._sorteio.randint(28, 56)
            self.nuvens.append(_Nuvem(
                x=i * (LARGURA_PX / QUANTIDADE_NUVENS) + self._sorteio.uniform(0, 30),
                y=self._sorteio.randint(8, 52),
                velocidade=self._sorteio.uniform(2.0, 6.0),
                superficie=_criarSurfaceNuvem(largura, self._sorteio),
            ))

        self.aves = [
            _Ave(40, 38, 7.0, "urubu", 0.0),
            _Ave(120, 52, 6.0, "urubu", 1.7),
            _Ave(250, 30, 8.0, "urubu", 3.1),
        ]
        #bando de asa-branca 
        for i in range(4):
            self.aves.append(_Ave(200 + i * 9, 70 + (i % 2) * 5, 26.0, "asabranca", i * 0.4))

        #faixas de calor tremulando
        self._faixasCalor = [
            (ALTURA_HORIZONTE - 24 + i * 4, self._sorteio.uniform(0, 6.28), self._sorteio.uniform(1.5, 2.5))
            for i in range(7)
        ]

        self.poeira = [
            _Graozinho(
                x=self._sorteio.uniform(0, LARGURA_JOGO),
                y=self._sorteio.uniform(110, 490),
                tamanho=self._sorteio.choice((2, 2, 3)),
                fator=self._sorteio.uniform(0.7, 1.3),
                velocidade=-self._sorteio.uniform(50.0, 120.0),       #vento sopra pra esquerda
                fase=self._sorteio.uniform(0, 6.28),
                cor=self._sorteio.choice(_Graozinho.CORES),
            )
            for _ in range(QUANTIDADE_POEIRA)
        ]

    def _rajada(self):
        """1.0 = vento normal. De tempos em tempos sobe até ~3x e volta"""
        return 1.0 + 2.2 * max(0.0, math.sin(self.tempo * 0.45)) ** 4

    def atualizar(self, dt=1.0 / 60.0):
        self.tempo += dt
        rajada = self._rajada()
        for nuvem in self.nuvens:
            nuvem.atualizar(dt)
        for ave in self.aves:
            ave.atualizar(dt)
        for grao in self.poeira:
            grao.atualizar(dt, rajada)

    def _desenharCalor(self):
        t = self.tempo
        for y, fase, vel in self._faixasCalor:
            for x in range(0, LARGURA_PX, 10):
                desvio = math.sin(x * 0.12 + t * vel + fase) * 2.0
                yy = round(y + math.sin(x * 0.05 + t * 1.3 + fase) * 1.2)
                xx = x + round(desvio)
                alfa = 34 + round(26 * (0.5 + 0.5 * math.sin(t * vel + fase + x * 0.03)))
                pygame.draw.line(self._camada, (255, 238, 190, alfa), (xx, yy), (xx + 5, yy), 1)

    def desenharFundo(self, superficie, escala=1.0, deslocamento=(0, 0), camera=0.0):
        """chame logo depois de desenhar a imagem de fundo (e antes do chão)"""
        self._camada.fill((0, 0, 0, 0))
        if NUVENS_ATIVAS:
            for nuvem in self.nuvens:
                nuvem.desenhar(self._camada, camera)
        self._desenharCalor()
        for ave in self.aves:
            ave.desenhar(self._camada, self.tempo, camera)

        tamanhoDestino = (round(LARGURA_JOGO * escala), round(ALTURA_JOGO * escala))
        if self._escalaCache != escala or self._superficieEscalada is None:
            self._escalaCache = escala
            self._superficieEscalada = pygame.transform.scale(self._camada, tamanhoDestino)
        else:
            pygame.transform.scale(self._camada, tamanhoDestino, self._superficieEscalada)
        superficie.blit(self._superficieEscalada, deslocamento)

    def desenharPoeira(self, superficie, escala=1.0, deslocamento=(0, 0), camera=0.0):
        """chame depois de desenhar a fase (poeira passando por cima do cenário)"""
        rajada = self._rajada()
        for grao in self.poeira:
            grao.desenhar(superficie, escala, deslocamento, camera, self.tempo, rajada)