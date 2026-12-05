import os

import pygame

from codigo.coletaveis import Agua, Alimento, KitPrimeirosSocorros
from codigo.configuracoes import alturaTela, larguraTela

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
        self.pontoInicial = (50, 440)

        self.plataformas = [
            pygame.Rect(0, 500, 960, 40),     # chão
            pygame.Rect(150, 400, 160, 20),
            pygame.Rect(400, 320, 160, 20),
            pygame.Rect(650, 400, 160, 20),
            pygame.Rect(300, 220, 120, 20),
            pygame.Rect(680, 200, 160, 20),
        ]

        self.coletaveis = pygame.sprite.Group(
            Agua(230, 380),
            Agua(470, 480),
            Alimento(480, 300),
            Alimento(760, 180),
            KitPrimeirosSocorros(730, 380),
            KitPrimeirosSocorros(360, 200),
        )

        # fundo (feito pelo ferramentas/gerarFundo.py)
        self._fundoOriginal = pygame.image.load(caminhoFundo).convert()
        self._escalaCache = None
        self._fundo = None
        self._imagensPlataformas = []
        self._imagensItens = {}

    # lógica
    def atualizar(self, jogador):
        jogador.atualizar(self.plataformas, self.largura)

        if jogador.rect.top > self.altura:
            jogador.renascer(*self.pontoInicial)

        for item in pygame.sprite.spritecollide(jogador, self.coletaveis, True):
            item.aplicar(jogador)

    def concluida(self, jogador):
        return False

    # desenho
    def _refazerCache(self, escala):
        """só refaz as imagens se a escala mudar, senao fica lento"""
        self._escalaCache = escala
        tamanho = (round(self.largura * escala), round(self.altura * escala))
        self._fundo = pygame.transform.smoothscale(self._fundoOriginal, tamanho)
        # pula o chão pq ele ja ta desenhado no fundo
        self._imagensPlataformas = [_criarPlataforma(p.w, p.h, escala) for p in self.plataformas[1:]]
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
        superficie.blit(self._fundo, deslocamento)
        for plataforma, imagem in zip(self.plataformas[1:], self._imagensPlataformas):
            superficie.blit(imagem, (deslocamentoX + round(plataforma.x * escala),
                                     deslocamentoY + round((plataforma.y - 4) * escala)))
        for item in self.coletaveis:
            imagem = self._imagemItem(item, escala)
            superficie.blit(imagem, (deslocamentoX + round(item.rect.x * escala),
                                     deslocamentoY + round(item.rect.y * escala)))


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