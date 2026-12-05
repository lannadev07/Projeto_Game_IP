import math
import os
import random

import pygame

from codigo.coletaveis import Agua, Alimento, KitPrimeirosSocorros
from codigo.configuracoes import alturaTela, larguraTela, quadrosPorSegundo
from codigo.efeitos import AnimaisTerrestres, CenarioAnimado, EntidadesPerigo

caminhoFundo = os.path.join(os.path.dirname(__file__), "..", "recursos", "fundos", "amazonia.png")


class FaseAmazonia:
    """fase da amazonia (rio seco + queimadas)"""

    def __init__(self):
        self.largura = larguraTela
        self.altura = alturaTela
        self.pontoInicial = (50, 432)

        self.plataformas = [
            pygame.Rect(0, 500, 960, 40),     # chão
            pygame.Rect(168, 412, 96, 24),
            pygame.Rect(310, 290, 72, 24),
            pygame.Rect(464, 376, 120, 24),
            pygame.Rect(640, 224, 96, 24),
            pygame.Rect(790, 392, 96, 24),
        ]

        # Coletáveis bem espalhados pelo mapa
        self.coletaveis = pygame.sprite.Group(
            Agua(216, 388),
            Alimento(524, 352),
            KitPrimeirosSocorros(838, 368),
        )
        self._sorteioFase = random.Random(2026)
        self._proximaPlataformaX = 960
        self._ultimoColetavelX = 838
        self._indiceColetavel = 0
        self._indiceAltura = 0
        self._gerarTrechoPlataformasAte(2800)

        # fundo contínuo sem emendas nem linha preta
        fundoBase = pygame.image.load(caminhoFundo).convert()
        self._fundoOriginal = _criarFundoContinuo(fundoBase)
        origW, origH = self._fundoOriginal.get_size()
        self._larguraFundo = max(self.largura, round(self.altura * (origW / origH)))
        self.cameraX = 0.0
        self._offsetFundo = 0.0
        self._tempo = 0.0
        self.cenarioAnimado = CenarioAnimado()
        self.animaisTerrestres = AnimaisTerrestres(chaoY=500)
        self.entidadesPerigo = EntidadesPerigo(chaoY=500)
        self._escalaCache = None
        self._fundo = None
        self._chaoTile = None
        self._cachePlataformas = {}
        self._imagensItens = {}

    def _gerarTrechoPlataformasAte(self, xLimite):
        """Gera colisores alternando alturas e espalha os coletáveis pelo mapa."""
        tipos = (Agua, Alimento, KitPrimeirosSocorros)
        alturasAlternadas = (410, 310, 225, 365, 260, 395, 290, 205)
        while self._proximaPlataformaX < xLimite:
            larguraPlat = self._sorteioFase.choice((84, 96, 114))
            yBase = alturasAlternadas[self._indiceAltura % len(alturasAlternadas)]
            self._indiceAltura += 1
            px = self._proximaPlataformaX
            self.plataformas.append(pygame.Rect(px, yBase, larguraPlat, 24))

            if px - self._ultimoColetavelX >= 340:
                tipoItem = tipos[self._indiceColetavel % len(tipos)]
                self._indiceColetavel += 1
                self.coletaveis.add(tipoItem(px + larguraPlat // 2, yBase - 24))
                self._ultimoColetavelX = px + larguraPlat // 2

            self._proximaPlataformaX = px + larguraPlat + self._sorteioFase.randint(95, 165)

    # lógica
    def atualizar(self, jogador):
        dt = 1.0 / quadrosPorSegundo
        self._tempo += dt
        self.cenarioAnimado.atualizar(dt)
        self.animaisTerrestres.atualizar(dt, self.cameraX, self.largura)
        self.entidadesPerigo.atualizar(dt, self.cameraX, self.largura)
        self._gerarTrechoPlataformasAte(self.cameraX + self.largura + 700)

        # garante chão infinito para o jogador continuar andando à direita
        self.plataformas[0].width = max(self.largura, jogador.rect.right + self.largura)
        jogador.atualizar(self.plataformas, None)

        for ent in self.entidadesPerigo.entidades:
            if jogador.rect.colliderect(ent.rect):
                jogador.sofrerDano(20.0)

        if jogador.rect.top > self.altura:
            jogador.renascer(*self.pontoInicial)
            self.cameraX = 0.0

        for item in pygame.sprite.spritecollide(jogador, self.coletaveis, True):
            item.aplicar(jogador)

        # câmera estilo Mario Bros.: trava no início esquerdo (0) e acompanha para a direita
        alvoCamera = max(0.0, jogador.rect.centerx - self.largura * 0.4)
        self.cameraX += (alvoCamera - self.cameraX) * 0.15
        if self.cameraX < 0.2:
            self.cameraX = 0.0

        # parallax contínuo do fundo + leve brisa
        self._offsetFundo = self.cameraX * 0.5 + math.sin(self._tempo * 0.45) * 10.0 + 10.0

    # desenho
    def _refazerCache(self, escala):
        """só refaz as imagens se a escala mudar, senao fica lento"""
        self._escalaCache = escala
        tamanhoFundo = (round(self._larguraFundo * escala), round(self.altura * escala))
        # scale (nearest-neighbor) mantém a estética pixel art nítida
        self._fundo = pygame.transform.scale(self._fundoOriginal, tamanhoFundo)
        self._chaoTile = _criarChaoRepetivel(escala)
        self._cachePlataformas = {}
        self._imagensItens = {}

    def _imagemPlataforma(self, plataforma, escala):
        chave = (plataforma.w, plataforma.h)
        if chave not in self._cachePlataformas:
            self._cachePlataformas[chave] = _criarPlataforma(plataforma.w, plataforma.h, escala)
        return self._cachePlataformas[chave]

    def _imagemItem(self, item, escala):
        chave = type(item)
        if chave not in self._imagensItens:
            largura, altura = item.imagem.get_size()
            self._imagensItens[chave] = pygame.transform.scale(
                item.imagem, (round(largura * escala), round(altura * escala)))
        return self._imagensItens[chave]

    def desenhar(self, superficie, escala=1.0, deslocamento=(0, 0)):
        if escala != self._escalaCache:
            self._refazerCache(escala)
        deslocamentoX, deslocamentoY = deslocamento
        larguraVisivel = round(self.largura * escala)
        alturaVisivel = round(self.altura * escala)
        viewport = pygame.Rect(deslocamentoX, deslocamentoY, larguraVisivel, alturaVisivel)

        clipAnterior = superficie.get_clip()
        superficie.set_clip(viewport)

        # Fundo repetido continuamente sem emendas nem linhas pretas
        larguraBloco = self._fundo.get_width()
        deslocFundoPx = round(self._offsetFundo * escala) % larguraBloco
        xTela = deslocamentoX - deslocFundoPx
        while xTela < deslocamentoX + larguraVisivel:
            superficie.blit(self._fundo, (xTela, deslocamentoY))
            xTela += larguraBloco

        self.cenarioAnimado.desenhar(superficie, escala, deslocamento, self._offsetFundo % self._larguraFundo)

        # Chão contínuo 1:1 com a câmera para acompanhar os passos do jogador
        tileW = self._chaoTile.get_width()
        chaoTelaY = deslocamentoY + round(500 * escala)
        deslocChaoPx = round(self.cameraX * escala) % tileW
        xChao = deslocamentoX - deslocChaoPx
        while xChao < deslocamentoX + larguraVisivel:
            superficie.blit(self._chaoTile, (xChao, chaoTelaY))
            xChao += tileW

        # Animais terrestres (capivaras e jabutis) e entidades de perigo no chão
        self.animaisTerrestres.desenhar(superficie, escala, deslocamento, self.cameraX, self.largura)
        self.entidadesPerigo.desenhar(superficie, escala, deslocamento, self.cameraX, self.largura)

        for plataforma in self.plataformas[1:]:
            xPlataforma = plataforma.x - self.cameraX
            if xPlataforma + plataforma.w < -40 or xPlataforma > self.largura + 40:
                continue
            imagem = self._imagemPlataforma(plataforma, escala)
            superficie.blit(imagem, (deslocamentoX + round(xPlataforma * escala),
                                     deslocamentoY + round((plataforma.y - 4) * escala)))

        for item in self.coletaveis:
            xItem = item.rect.x - self.cameraX
            if xItem + item.rect.w < -40 or xItem > self.largura + 40:
                continue
            imagem = self._imagemItem(item, escala)
            flutuacao = math.sin(self._tempo * 3.5 + item.rect.x * 0.05) * 3.0
            superficie.blit(imagem, (deslocamentoX + round(xItem * escala),
                                     deslocamentoY + round((item.rect.y + flutuacao) * escala)))

        superficie.set_clip(clipAnterior)


def _criarFundoContinuo(fundo):
    """Cria uma continuação contínua com interpolação cosseno na junção das árvores."""
    w, h = fundo.get_size()
    sobreposicao = 52
    larguraLoop = w - sobreposicao
    continuo = pygame.Surface((larguraLoop, h)).convert()
    continuo.blit(fundo, (0, 0), pygame.Rect(0, 0, larguraLoop, h))

    # Mistura suave por pixel (curva cosseno) entre a árvore da direita e a da esquerda
    for x in range(sobreposicao):
        t = 0.5 * (1.0 - math.cos(math.pi * x / sobreposicao))
        for y in range(h):
            cDir = fundo.get_at((larguraLoop + x, y))
            cEsq = fundo.get_at((x, y))
            r = round(cDir.r * (1.0 - t) + cEsq.r * t)
            g = round(cDir.g * (1.0 - t) + cEsq.g * t)
            b = round(cDir.b * (1.0 - t) + cEsq.b * t)
            continuo.set_at((x, y), (r, g, b))
    return continuo


def _criarChaoRepetivel(escala):
    """Cria um tile contínuo de chão amazônico (grama + terra) em pixel art 2D."""
    wPx, hPx = 16, 14
    base = pygame.Surface((wPx, hPx))
    terra = (92, 53, 30)
    terraEscura = (66, 36, 20)
    terraClara = (118, 71, 40)
    gramaLuz = (140, 224, 99)
    grama = (47, 168, 79)
    gramaSombra = (24, 98, 46)

    for y in range(hPx):
        for x in range(wPx):
            if y == 0:
                cor = gramaLuz
            elif y == 1:
                cor = grama
            elif y == 2:
                cor = gramaSombra if (x % 3 != 0) else terraEscura
            elif y == 3 and x % 3 == 1:
                cor = gramaSombra
            elif (x + y * 5) % 9 == 0:
                cor = terraEscura
            elif (x * 3 + y) % 11 == 0:
                cor = terraClara
            else:
                cor = terra
            base.set_at((x, y), cor)

    return pygame.transform.scale(base, (max(1, round(48 * escala)), max(1, round(42 * escala))))


def _criarPlataforma(largura, altura, escala):
    """Desenha uma plataforma de escalada em pixel art 2D (tronco/terra com musgo amazônico)."""
    wPx = max(12, round(largura / 3))
    hPx = max(7, round((altura + 2) / 3))
    base = pygame.Surface((wPx, hPx), pygame.SRCALPHA)

    contorno = (26, 16, 10)
    madeira = (108, 64, 34)
    madeiraEscura = (74, 42, 22)
    madeiraClara = (140, 88, 48)
    gramaLuz = (132, 224, 94)
    grama = (42, 164, 72)
    gramaSombra = (22, 104, 48)

    for y in range(1, hPx - 1):
        for x in range(1, wPx - 1):
            if y == hPx - 2:
                cor = madeiraEscura
            elif y == 1:
                cor = gramaLuz
            elif y == 2:
                cor = grama
            elif y == 3:
                cor = gramaSombra if (x % 3 != 0) else madeira
            elif (x + y * 3) % 7 == 0:
                cor = madeiraEscura
            elif (x * 2 + y) % 9 == 0:
                cor = madeiraClara
            else:
                cor = madeira
            base.set_at((x, y), cor)

    for x in range(1, wPx - 1):
        base.set_at((x, 0), contorno)
        base.set_at((x, hPx - 2), contorno)
    for y in range(1, hPx - 2):
        base.set_at((0, y), contorno)
        base.set_at((wPx - 1, y), contorno)

    for x in range(2, wPx - 2):
        if x % 4 == 1:
            base.set_at((x, 3), grama)
            if hPx > 7:
                base.set_at((x, 4), gramaSombra)
        if x % 11 == 3:
            base.set_at((x, 0), (255, 86, 138))
        elif x % 13 == 8:
            base.set_at((x, 0), (255, 209, 102))

    destino = (max(1, round(largura * escala)), max(1, round((altura + 6) * escala)))
    return pygame.transform.scale(base, destino)
