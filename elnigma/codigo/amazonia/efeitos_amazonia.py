import math
import random

import pygame

LARGURA_PX = 320
ALTURA_PX = 180


class _Passaro:
    """Pássaro amazônico em pixel art voando pelo cenário."""

    ESPECIES = {
        "arara_vermelha": {
            "corpo": (230, 57, 70),
            "asa": (255, 209, 102),
            "ponta": (29, 112, 184),
            "bico": (255, 243, 176),
            "grande": True,
        },
        "arara_azul": {
            "corpo": (29, 112, 184),
            "asa": (255, 183, 3),
            "ponta": (17, 138, 178),
            "bico": (40, 40, 45),
            "grande": True,
        },
        "periquito": {
            "corpo": (56, 176, 88),
            "asa": (140, 224, 99),
            "ponta": (255, 209, 102),
            "bico": (255, 190, 90),
            "grande": False,
        },
        "distante": {
            "corpo": (34, 48, 56),
            "asa": (52, 68, 76),
            "ponta": (34, 48, 56),
            "bico": (34, 48, 56),
            "grande": False,
        },
    }

    def __init__(self, x, y, velocidade, especie, fase):
        self.x = float(x)
        self.yBase = float(y)
        self.velocidade = float(velocidade)
        self.especie = especie
        self.fase = fase

    def atualizar(self, dt):
        self.x += self.velocidade * dt
        if self.velocidade > 0 and self.x > LARGURA_PX + 14:
            self.x = -14.0
        elif self.velocidade < 0 and self.x < -14:
            self.x = float(LARGURA_PX + 14)

    def desenhar(self, superficie, tempo):
        dados = self.ESPECIES[self.especie]
        direcao = 1 if self.velocidade >= 0 else -1
        px = round(self.x)
        py = round(self.yBase + math.sin(tempo * 2.4 + self.fase) * 2.2)
        batida = int((tempo * 8.0 + self.fase) % 4)

        if self.especie == "distante":
            cor = dados["corpo"]
            if batida == 0:
                superficie.set_at((px, py), cor)
                superficie.set_at((px - 1, py - 1), cor)
                superficie.set_at((px + 1, py - 1), cor)
            elif batida == 2:
                superficie.set_at((px, py), cor)
                superficie.set_at((px - 1, py + 1), cor)
                superficie.set_at((px + 1, py + 1), cor)
            else:
                pygame.draw.line(superficie, cor, (px - 1, py), (px + 1, py))
            return

        corpo = dados["corpo"]
        asa = dados["asa"]
        ponta = dados["ponta"]
        bico = dados["bico"]

        if dados["grande"]:
            for i in range(1, 4):
                superficie.set_at((px - direcao * (i + 1), py + (i // 2)), ponta if i == 3 else corpo)
            pygame.draw.rect(superficie, corpo, (px - 1, py, 3, 2))
            superficie.set_at((px + direcao * 2, py), corpo)
            superficie.set_at((px + direcao * 3, py), bico)

            if batida == 0:
                superficie.set_at((px, py - 1), asa)
                superficie.set_at((px - direcao, py - 2), asa)
                superficie.set_at((px - direcao * 2, py - 3), ponta)
            elif batida == 2:
                superficie.set_at((px, py + 2), asa)
                superficie.set_at((px - direcao, py + 3), ponta)
            else:
                superficie.set_at((px, py - 1), asa)
                superficie.set_at((px - direcao, py - 1), ponta)
        else:
            pygame.draw.line(superficie, corpo, (px - direcao * 2, py), (px + direcao, py))
            superficie.set_at((px + direcao * 2, py), bico)
            if batida == 0:
                superficie.set_at((px, py - 1), asa)
                superficie.set_at((px - direcao, py - 2), ponta)
            elif batida == 2:
                superficie.set_at((px, py + 1), asa)
            else:
                superficie.set_at((px, py - 1), ponta)


class _FolhaVento:
    """Folha verde ou pétala tropical levada pela brisa da floresta."""

    def __init__(self, x, y, vx, vy, fase, cor):
        self.x = float(x)
        self.y = float(y)
        self.vx = vx
        self.vy = vy
        self.fase = fase
        self.cor = cor

    def atualizar(self, dt, tempo):
        self.x += (self.vx + math.sin(tempo * 2.0 + self.fase) * 4.0) * dt
        self.y += self.vy * dt
        if self.x > LARGURA_PX + 4:
            self.x = -4.0
        if self.y > ALTURA_PX - 14:
            self.y = 8.0

    def desenhar(self, superficie):
        px, py = round(self.x), round(self.y)
        if 0 <= px < LARGURA_PX and 0 <= py < ALTURA_PX:
            superficie.set_at((px, py), self.cor)


class _ParticulaFumaca:
    """Partícula de fumaça ou brasa subindo da zona de queimada."""

    def __init__(self, x, y, vx, vy, vidaMax, raioMax, ehBrasa=False):
        self.x = float(x)
        self.y = float(y)
        self.vx = vx
        self.vy = vy
        self.vida = 0.0
        self.vidaMax = vidaMax
        self.raioMax = raioMax
        self.ehBrasa = ehBrasa

    def atualizar(self, dt, tempo):
        self.vida += dt
        onda = math.sin(tempo * 3.0 + self.y * 0.15) * 4.0
        self.x += (self.vx + onda) * dt
        self.y += self.vy * dt
        return self.vida < self.vidaMax

    def desenhar(self, superficie, offsetPx):
        t = self.vida / self.vidaMax
        px = round(self.x - offsetPx)
        py = round(self.y)
        if not (0 <= px < LARGURA_PX and 0 <= py < ALTURA_PX):
            return
        if self.ehBrasa:
            cor = (255, 224, 102, 230) if t < 0.45 else (255, 110, 26, 170)
            superficie.set_at((px, py), cor)
            return

        raio = max(1, round(1 + t * self.raioMax))
        alfa = max(20, round(130 * (1.0 - t)))
        if t < 0.35:
            cor = (72, 62, 66, alfa)
        elif t < 0.7:
            cor = (104, 92, 96, alfa)
        else:
            cor = (138, 126, 130, alfa)
        pygame.draw.circle(superficie, cor, (px, py), raio)


class CenarioAnimado:
    """Pássaros voando, folhas ao vento e fogo/fumaça alinhados à nova imagem da Amazônia."""

    def __init__(self):
        self.tempo = 0.0
        self._sorteio = random.Random(101)
        self._camada = pygame.Surface((LARGURA_PX, ALTURA_PX), pygame.SRCALPHA)
        self._escalaCache = None
        self._superficieEscalada = None

        # Pássaros voando pelo céu e copas
        self.passaros = [
            _Passaro(25, 28, 22.0, "arara_vermelha", 0.0),
            _Passaro(42, 34, 22.0, "arara_azul", 1.1),
            _Passaro(210, 22, -18.0, "arara_azul", 2.2),
            _Passaro(120, 44, 16.0, "periquito", 0.7),
            _Passaro(132, 48, 16.0, "periquito", 1.8),
            _Passaro(85, 20, 11.0, "distante", 0.3),
            _Passaro(93, 24, 11.0, "distante", 1.5),
            _Passaro(175, 36, -10.0, "distante", 2.9),
        ]

        # Folhas e pétalas levadas pelo vento da mata
        coresFolhas = [(86, 204, 88), (140, 224, 99), (255, 92, 138), (255, 209, 102)]
        self.folhas = [
            _FolhaVento(
                self._sorteio.uniform(0, LARGURA_PX),
                self._sorteio.uniform(15, 140),
                self._sorteio.uniform(8.0, 16.0),
                self._sorteio.uniform(4.0, 9.0),
                self._sorteio.uniform(0, 6.28),
                self._sorteio.choice(coresFolhas),
            )
            for _ in range(18)
        ]

        # Focos de queimada alinhados ao incêndio ao fundo à direita em amazonia.png
        # (coordenadas no espaço do fundo estendido, antes do deslocamento de câmera)
        self.focosFogo = [
            (242, 66, 12, 11),
            (270, 56, 14, 13),
            (305, 68, 12, 10),
        ]
        self._particulas = []
        self._acumuladorSpawn = 0.0

    def atualizar(self, dt=1.0 / 60.0):
        self.tempo += dt
        for passaro in self.passaros:
            passaro.atualizar(dt)
        for folha in self.folhas:
            folha.atualizar(dt, self.tempo)

        self._acumuladorSpawn += dt
        while self._acumuladorSpawn >= 0.08:
            self._acumuladorSpawn -= 0.08
            for fx, fy, larg, _ in self.focosFogo:
                if self._sorteio.random() < 0.7:
                    px = fx + self._sorteio.uniform(-larg * 0.4, larg * 0.4)
                    self._particulas.append(
                        _ParticulaFumaca(
                            px, fy - 4,
                            vx=self._sorteio.uniform(3.0, 9.0),
                            vy=self._sorteio.uniform(-20.0, -12.0),
                            vidaMax=self._sorteio.uniform(1.6, 2.8),
                            raioMax=self._sorteio.uniform(2.5, 4.5),
                            ehBrasa=False,
                        )
                    )
                if self._sorteio.random() < 0.45:
                    px = fx + self._sorteio.uniform(-larg * 0.5, larg * 0.5)
                    self._particulas.append(
                        _ParticulaFumaca(
                            px, fy - 3,
                            vx=self._sorteio.uniform(2.0, 12.0),
                            vy=self._sorteio.uniform(-28.0, -16.0),
                            vidaMax=self._sorteio.uniform(0.9, 1.5),
                            raioMax=1.0,
                            ehBrasa=True,
                        )
                    )

        self._particulas = [p for p in self._particulas if p.atualizar(dt, self.tempo)]

    def _desenharFogo(self, offsetPx):
        for fx, fy, larg, alt in self.focosFogo:
            baseX = round(fx - offsetPx)
            for dx in range(-larg // 2, larg // 2 + 1):
                distCentro = abs(dx) / max(1.0, larg / 2.0)
                alturaColuna = round(alt * (1.0 - 0.55 * distCentro) * (0.7 + 0.35 * math.sin(self.tempo * 10.0 + dx * 1.5 + fx)))
                desvioPonta = round(math.sin(self.tempo * 7.5 + dx + fx) * 1.2)
                for dy in range(max(1, alturaColuna)):
                    t = dy / max(1, alturaColuna)
                    px = baseX + dx + (desvioPonta if t > 0.6 else 0)
                    py = fy - dy
                    if not (0 <= px < LARGURA_PX and 0 <= py < ALTURA_PX):
                        continue
                    if t < 0.3:
                        cor = (255, 243, 176, 230)
                    elif t < 0.65:
                        cor = (255, 190, 45, 210)
                    else:
                        cor = (235, 85, 24, 180)
                    self._camada.set_at((px, py), cor)

    def desenhar(self, superficie, escala=1.0, deslocamento=(0, 0), offsetFundo=0.0):
        self._camada.fill((0, 0, 0, 0))
        offsetPx = offsetFundo / 3.0  # converte de 960x540 para grade 320x180

        for particula in self._particulas:
            particula.desenhar(self._camada, offsetPx)

        self._desenharFogo(offsetPx)

        for folha in self.folhas:
            folha.desenhar(self._camada)

        for passaro in self.passaros:
            passaro.desenhar(self._camada, self.tempo)

        tamanhoDestino = (round(960 * escala), round(540 * escala))
        if self._escalaCache != escala or self._superficieEscalada is None:
            self._escalaCache = escala
            self._superficieEscalada = pygame.transform.scale(self._camada, tamanhoDestino)
        else:
            pygame.transform.scale(self._camada, tamanhoDestino, self._superficieEscalada)

        superficie.blit(self._superficieEscalada, deslocamento)


def _gradeParaSurface(grade, paleta, larguraFinal, alturaFinal):
    """Converte uma matriz pixel art em Surface escalada com nearest-neighbor."""
    h = len(grade)
    w = len(grade[0])
    base = pygame.Surface((w, h), pygame.SRCALPHA)
    for y, linha in enumerate(grade):
        for x, ch in enumerate(linha):
            if ch != ".":
                base.set_at((x, y), paleta[ch])
    return pygame.transform.scale(base, (larguraFinal, alturaFinal))


class _AnimalTerrestre:
    """Animal amazônico (capivara / jabuti) andando pelo chão."""

    def __init__(self, x, baseY, alcance, velocidade, quadros, sorteio):
        self.x = float(x)
        self.baseY = baseY
        self.minX = x - alcance
        self.maxX = x + alcance
        self.velocidade = velocidade
        self.direcao = sorteio.choice((-1, 1))
        self.quadros = quadros
        self.tempo = sorteio.uniform(0.0, 5.0)
        self.pausa = 0.0
        self._sorteio = sorteio

    def atualizar(self, dt):
        self.tempo += dt
        if self.pausa > 0:
            self.pausa -= dt
            return
        self.x += self.direcao * self.velocidade * dt
        if self.x <= self.minX:
            self.x = self.minX
            self.direcao = 1
            self.pausa = self._sorteio.uniform(0.6, 1.6)
        elif self.x >= self.maxX:
            self.x = self.maxX
            self.direcao = -1
            self.pausa = self._sorteio.uniform(0.6, 1.6)
        elif self._sorteio.random() < 0.004:
            self.pausa = self._sorteio.uniform(0.5, 1.4)

    def desenhar(self, superficie, escala, deslocamento, cameraX, larguraTela):
        xTela = self.x - cameraX
        if xTela < -90 or xTela > larguraTela + 90:
            return
        indice = 0 if self.pausa > 0 else int(self.tempo * 5.0) % len(self.quadros)
        imagem = self.quadros[indice]
        if self.direcao == -1:
            imagem = pygame.transform.flip(imagem, True, False)
        w = round(imagem.get_width() * escala)
        h = round(imagem.get_height() * escala)
        imgEscalada = pygame.transform.scale(imagem, (max(1, w), max(1, h)))
        px = deslocamento[0] + round((xTela - imagem.get_width() / 2) * escala)
        py = deslocamento[1] + round(self.baseY * escala) - h
        superficie.blit(imgEscalada, (px, py))


class AnimaisTerrestres:
    """Gerencia capivaras e jabutis caminhando pelo chão da Amazônia."""

    def __init__(self, chaoY=500):
        self.chaoY = chaoY
        self._sorteio = random.Random(77)
        self._sprites = self._criarSprites()
        self.animais = []
        self._proximoX = 190
        self.garantirAte(2800)

    def _criarSprites(self):
        paletaCapivara = {
            "O": (34, 18, 10),
            "c": (146, 92, 52),
            "C": (182, 120, 72),
            "H": (208, 148, 96),
            "s": (104, 62, 34),
            "n": (62, 34, 20),
            "e": (18, 14, 12),
            "w": (245, 240, 232),
        }
        cap1 = _gradeParaSurface([
            "................OO........",
            "...............OcsO.......",
            ".....OOOOOOO..OccccOOO....",
            "...OOHHHHHHCcOccccewccO...",
            "..OHHHHHHHHHcccccccccnnO..",
            ".OHCCCCCCCCCcccccccccnnnO.",
            "OCCCCCCCCCCCcccccccccsOOO.",
            "OccccccccccccccccccssO....",
            ".OssssssssssssssssssO.....",
            "..OsssO..OsssO..OsssO.....",
            "..OnnnO..OnnnO..OnnnO.....",
            "...OOO....OOO....OOO......",
        ], paletaCapivara, 72, 40)
        cap2 = _gradeParaSurface([
            "................OO........",
            "...............OcsO.......",
            ".....OOOOOOO..OccccOOO....",
            "...OOHHHHHHCcOccccewccO...",
            "..OHHHHHHHHHcccccccccnnO..",
            ".OHCCCCCCCCCcccccccccnnnO.",
            "OCCCCCCCCCCCcccccccccsOOO.",
            "OccccccccccccccccccssO....",
            ".OssssssssssssssssssO.....",
            ".OsssO...OsssO.OsssO......",
            ".OnnnO...OnnnO.OnnnO......",
            "..OOO.....OOO...OOO.......",
        ], paletaCapivara, 72, 40)
        cap3 = _gradeParaSurface([
            "................OO........",
            "...............OcsO.......",
            ".....OOOOOOO..OccccOOO....",
            "...OOHHHHHHCcOccccewccO...",
            "..OHHHHHHHHHcccccccccnnO..",
            ".OHCCCCCCCCCcccccccccnnnO.",
            "OCCCCCCCCCCCcccccccccsOOO.",
            "OccccccccccccccccccssO....",
            ".OssssssssssssssssssO.....",
            "...OsssO.OsssO...OsssO....",
            "...OnnnO.OnnnO...OnnnO....",
            "....OOO...OOO.....OOO.....",
        ], paletaCapivara, 72, 40)
        filhote1 = pygame.transform.scale(cap1, (46, 26))
        filhote2 = pygame.transform.scale(cap2, (46, 26))
        filhote3 = pygame.transform.scale(cap3, (46, 26))

        paletaJabuti = {
            "O": (24, 16, 10),
            "k": (62, 50, 32),
            "K": (108, 86, 48),
            "y": (228, 178, 62),
            "g": (68, 114, 52),
            "r": (214, 78, 42),
            "e": (18, 14, 10),
        }
        jab1 = _gradeParaSurface([
            ".....OOOOOOOO.......",
            "...OOkKyKKyKkOO.....",
            "..OkKyKkkkkKyKkO....",
            ".OkKKKKKKKKKKKKkO.OO",
            "OkkkkkkkkkkkkkkkkOge",
            "OkkkkkkkkkkkkkkkkOgr",
            ".OOgrOO....OOgrOO...",
            "...OOO.......OOO....",
        ], paletaJabuti, 40, 20)
        jab2 = _gradeParaSurface([
            ".....OOOOOOOO.......",
            "...OOkKyKKyKkOO.....",
            "..OkKyKkkkkKyKkO....",
            ".OkKKKKKKKKKKKKkO.OO",
            "OkkkkkkkkkkkkkkkkOge",
            "OkkkkkkkkkkkkkkkkOgr",
            "..OOgrOO..OOgrOO....",
            "....OOO.....OOO.....",
        ], paletaJabuti, 40, 20)

        return {
            "capivara": [cap1, cap2, cap3, cap2],
            "filhote": [filhote1, filhote2, filhote3, filhote2],
            "jabuti": [jab1, jab2],
        }

    def garantirAte(self, xMaximo):
        while self._proximoX < xMaximo:
            tipo = self._sorteio.choice(("capivara", "capivara", "filhote", "jabuti"))
            vel = {"capivara": 28.0, "filhote": 34.0, "jabuti": 14.0}[tipo]
            alcance = self._sorteio.randint(90, 170)
            self.animais.append(
                _AnimalTerrestre(self._proximoX, self.chaoY, alcance, vel, self._sprites[tipo], self._sorteio)
            )
            if tipo == "capivara" and self._sorteio.random() < 0.45:
                # Filhote acompanhando perto da capivara adulta
                self.animais.append(
                    _AnimalTerrestre(self._proximoX + 38, self.chaoY, alcance, 30.0, self._sprites["filhote"], self._sorteio)
                )
            self._proximoX += self._sorteio.randint(280, 440)

    def atualizar(self, dt, cameraX, larguraTela):
        self.garantirAte(cameraX + larguraTela + 600)
        for animal in self.animais:
            animal.atualizar(dt)

    def desenhar(self, superficie, escala=1.0, deslocamento=(0, 0), cameraX=0.0, larguraTela=960):
        for animal in self.animais:
            animal.desenhar(superficie, escala, deslocamento, cameraX, larguraTela)


class _EntidadePerigo:
    """Entidade de perigo (cobra coral / brasa) que causa dano ao jogador ao encostar."""

    def __init__(self, x, baseY, alcance, velocidade, quadros):
        self.x = float(x)
        self.baseY = baseY
        self.minX = x - alcance
        self.maxX = x + alcance
        self.velocidade = velocidade
        self.direcao = -1
        self.quadros = quadros
        self.tempo = 0.0
        self.rect = pygame.Rect(round(x - 16), baseY - 14, 32, 14)

    def atualizar(self, dt):
        self.tempo += dt
        self.x += self.direcao * self.velocidade * dt
        if self.x <= self.minX:
            self.x = self.minX
            self.direcao = 1
        elif self.x >= self.maxX:
            self.x = self.maxX
            self.direcao = -1
        self.rect.midbottom = (round(self.x), self.baseY)

    def desenhar(self, superficie, escala, deslocamento, cameraX, larguraTela):
        xTela = self.x - cameraX
        if xTela < -60 or xTela > larguraTela + 60:
            return
        indice = int(self.tempo * 6.0) % len(self.quadros)
        imagem = self.quadros[indice]
        if self.direcao == -1:
            imagem = pygame.transform.flip(imagem, True, False)
        w = round(imagem.get_width() * escala)
        h = round(imagem.get_height() * escala)
        imgEscalada = pygame.transform.scale(imagem, (max(1, w), max(1, h)))
        px = deslocamento[0] + round((xTela - imagem.get_width() / 2) * escala)
        py = deslocamento[1] + round(self.baseY * escala) - h
        superficie.blit(imgEscalada, (px, py))


class EntidadesPerigo:
    """Gerencia entidades hostis (cobras corais) espalhadas pelo chão."""

    def __init__(self, chaoY=500):
        self.chaoY = chaoY
        self._sorteio = random.Random(303)
        paleta = {
            "O": (20, 14, 14),
            "r": (224, 38, 42),
            "w": (244, 240, 224),
            "k": (32, 28, 34),
            "e": (255, 220, 80),
        }
        q1 = _gradeParaSurface([
            "............OOO...",
            "...........OrkeO..",
            "..OO..OO..OrrrkO..",
            ".OrkOOrkOOrwrrO...",
            "OrwkOrwkOrwkO.....",
            ".OO..OO..OO.......",
        ], paleta, 38, 16)
        q2 = _gradeParaSurface([
            "............OOO...",
            "...........OrkeO..",
            "...OO..OO.OrrrkO..",
            "..OrkOOrkOOrwrrO..",
            ".OrwkOrwkOrwkO....",
            "..OO..OO..OO......",
        ], paleta, 38, 16)
        self._quadros = [q1, q2]
        self.entidades = []
        self._proximoX = 640
        self.garantirAte(2800)

    def garantirAte(self, xMaximo):
        while self._proximoX < xMaximo:
            alcance = self._sorteio.randint(70, 130)
            vel = self._sorteio.uniform(42.0, 58.0)
            self.entidades.append(_EntidadePerigo(self._proximoX, self.chaoY, alcance, vel, self._quadros))
            self._proximoX += self._sorteio.randint(520, 740)

    def atualizar(self, dt, cameraX, larguraTela):
        self.garantirAte(cameraX + larguraTela + 600)
        for ent in self.entidades:
            ent.atualizar(dt)

    def desenhar(self, superficie, escala=1.0, deslocamento=(0, 0), cameraX=0.0, larguraTela=960):
        for ent in self.entidades:
            ent.desenhar(superficie, escala, deslocamento, cameraX, larguraTela)
