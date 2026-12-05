import math
import os
import random

import pygame

from codigo.coletaveis import Agua, Alimento, KitPrimeirosSocorros
from codigo.configuracoes import alturaTela, larguraTela, quadrosPorSegundo
from codigo.efeitos import AnimaisTerrestres, CenarioAnimado, EntidadesPerigo

pastaRecursos = os.path.join(os.path.dirname(__file__), "..", "recursos")

caminhoFundo = os.path.join(pastaRecursos, "fundos", "amazonia.png")

caminhoFundoCaatinga = os.path.join(pastaRecursos, "fundos", "caatinga_fundo.png")

caminhoChaoCaatinga = os.path.join(pastaRecursos, "terreno", "chao_fase_1.png")

caminhoCacto = os.path.join(pastaRecursos, "obstaculos", "cacto_01.png")


class FaseAmazonia:
    """fase da amazonia (rio seco + queimadas)"""

    camera = 0   # fase de tela única, câmera parada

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

    def concluida(self, jogador):
        return False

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


class FaseCaatinga:
    """primeira fase: caatinga, mapa infinito (se repete a cada 'periodo' px)
    com buracos no chão e câmera que segue o jogador"""

    periodo = 2080                           # tamanho de um pedaço, depois dele tudo se repete
    posicoesCactos = (300, 700, 1100, 1500, 1850)

    def __init__(self):
        self.largura = 10 ** 9               # sem limite na direita (o da esquerda é o 0)
        self.altura = alturaTela
        self.pontoInicial = (80, 430)
        self.camera = 0                      # x do mundo que fica na borda esquerda da tela

        # chão em blocos, os espaços entre eles são os buracos
        self._base = [
            pygame.Rect(0, 500, 400, 90),
            pygame.Rect(480, 500, 300, 90),
            pygame.Rect(850, 500, 350, 90),
            pygame.Rect(1270, 500, 350, 90),
            pygame.Rect(1700, 500, 300, 90),
        ]
        self.plataformas = list(self._base)
        self._voltas = (-1, 0, 1)

        # (a posição é o centro do item)
        self.coletaveis = pygame.sprite.Group(
            Agua(232, 472),
            Alimento(612, 472),
            KitPrimeirosSocorros(1012, 472),
        )

        try:
            self._fundoOriginal = pygame.image.load(caminhoFundoCaatinga).convert()
        except (pygame.error, FileNotFoundError):
            self._fundoOriginal = None
        chao = pygame.image.load(caminhoChaoCaatinga).convert_alpha()
        # corta a parte transparente do png do chão
        self._chaoOriginal = chao.subsurface(chao.get_bounding_rect(min_alpha=128)).copy()
        self._cactoOriginal = pygame.image.load(caminhoCacto).convert_alpha()

        self._escalaCache = None
        self._fundo = None
        self._imagensChao = []
        self._cacto = None
        self._imagensItens = {}

    # lógica
    def atualizar(self, jogador):
        # cria as plataformas do pedaço anterior, do atual e do próximo
        volta = jogador.rect.centerx // self.periodo
        self._voltas = (volta - 1, volta, volta + 1)
        self.plataformas = [p.move(k * self.periodo, 0) for k in self._voltas for p in self._base]

        jogador.atualizar(self.plataformas, self.largura)

        # caiu no buraco: volta pro início
        if jogador.rect.top > self.altura:
            jogador.renascer(*self.pontoInicial)

        for item in pygame.sprite.spritecollide(jogador, self.coletaveis, True):
            item.aplicar(jogador)

        self.camera = max(0, jogador.rect.centerx - larguraTela // 2)

    def concluida(self, jogador):
        """quando passa pra próxima fase. Por enquanto: pegou todos os itens.
        (troque pela condição que quiser)"""
        return len(self.coletaveis) == 0

    # desenho
    def _refazerCache(self, escala):
        self._escalaCache = escala
        if self._fundoOriginal:
            tamanho = (round(larguraTela * escala), round(alturaTela * escala))
            self._fundo = pygame.transform.smoothscale(self._fundoOriginal, tamanho)
        self._imagensChao = [
            pygame.transform.smoothscale(self._chaoOriginal, (round(p.w * escala), round(p.h * escala)))
            for p in self._base
        ]
        self._cacto = pygame.transform.smoothscale(self._cactoOriginal, (round(60 * escala), round(90 * escala)))
        self._imagensItens = {}

    def _imagemItem(self, item, escala):
        chave = type(item)
        if chave not in self._imagensItens:
            largura, altura = item.imagem.get_size()
            self._imagensItens[chave] = pygame.transform.smoothscale(
                item.imagem, (round(largura * escala), round(altura * escala)))
        return self._imagensItens[chave]

    def desenhar(self, superficie, escala=1.0, deslocamento=(0, 0)):
        if escala != self._escalaCache:
            self._refazerCache(escala)
        deslocamentoX, deslocamentoY = deslocamento
        camera = self.camera

        # fundo com parallax (anda 1/3 da câmera), repetido
        if self._fundo:
            larguraFundo = self._fundo.get_width()
            posicao = -round(camera * escala / 3) % larguraFundo
            superficie.blit(self._fundo, (deslocamentoX + posicao - larguraFundo, deslocamentoY))
            superficie.blit(self._fundo, (deslocamentoX + posicao, deslocamentoY))
        else:
            superficie.fill((240, 190, 120))

        # chão
        for k in self._voltas:
            for plataforma, imagem in zip(self._base, self._imagensChao):
                x = plataforma.x + k * self.periodo - camera
                if -400 < x < larguraTela:
                    superficie.blit(imagem, (deslocamentoX + round(x * escala),
                                             deslocamentoY + round((plataforma.y - 25) * escala)))

        # cactos decorativos
        for k in self._voltas:
            for xBase in self.posicoesCactos:
                x = xBase + k * self.periodo - camera - 30
                if -60 < x < larguraTela:
                    superficie.blit(self._cacto, (deslocamentoX + round(x * escala),
                                                  deslocamentoY + round(410 * escala)))

        for item in self.coletaveis:
            imagem = self._imagemItem(item, escala)
            superficie.blit(imagem, (deslocamentoX + round((item.rect.x - camera) * escala),
                                     deslocamentoY + round(item.rect.y * escala)))


def _criarPlataforma(largura, altura, escala):
    """desenha uma plataforma de terra com grama"""
    k = escala
    larguraPx, alturaPx = round(largura * k), round((altura + 10) * k)
    superficie = pygame.Surface((larguraPx, alturaPx), pygame.SRCALPHA)
    contorno = (42, 30, 18)
    topo = round(4 * k)
    corpo = pygame.Rect(0, topo, larguraPx, alturaPx - topo - round(3 * k))
    pygame.draw.rect(superficie, contorno, corpo, border_radius=round(8 * k))
    pygame.draw.rect(superficie, (122, 74, 42), corpo.inflate(-round(4 * k), -round(4 * k)),
                     border_radius=round(7 * k))
    sombra = corpo.inflate(-round(4 * k), -round(4 * k))
    sombra.top = sombra.bottom - round(7 * k)
    sombra.height = round(5 * k)
    pygame.draw.rect(superficie, (94, 55, 32), sombra, border_radius=round(4 * k))
    for indice in range(round(largura / 26)):
        x = round((10 + indice * 26 + (indice % 2) * 7) * k)
        pygame.draw.ellipse(superficie, (94, 55, 32), (x, topo + round(11 * k), round(10 * k), round(4 * k)))
    # grama
    alturaGrama = round(9 * k)
    pygame.draw.rect(superficie, contorno, (0, 0, larguraPx, alturaGrama + round(2 * k)), border_radius=round(5 * k))
    pygame.draw.rect(superficie, (176, 170, 72),
                     (round(2 * k), round(2 * k), larguraPx - round(4 * k), alturaGrama - round(2 * k)),
                     border_radius=round(4 * k))
    # pontinhas da grama
    passo = round(14 * k)
    for indice, x in enumerate(range(round(6 * k), larguraPx - round(10 * k), passo)):
        queda = round((5 if indice % 2 else 8) * k)
        pontos = [(x, alturaGrama - round(1 * k)), (x + passo, alturaGrama - round(1 * k)),
                  (x + passo // 2, alturaGrama + queda)]
        pygame.draw.polygon(superficie, (150, 140, 58), pontos)
    pygame.draw.rect(superficie, (206, 200, 114), (round(4 * k), round(3 * k), larguraPx - round(8 * k), round(2 * k)))
    return superficie
