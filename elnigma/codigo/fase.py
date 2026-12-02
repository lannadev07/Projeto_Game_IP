import os

import pygame

from codigo.coletaveis import Agua, Alimento, KitPrimeirosSocorros
from codigo.configuracoes import alturaTela, larguraTela

caminhoFundo = os.path.join(os.path.dirname(__file__), "..", "recursos", "fundos", "amazonia.png")


class FaseAmazonia:
    """fase da amazonia (rio seco + queimadas)"""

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
