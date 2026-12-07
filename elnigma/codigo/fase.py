import math
import os
import random

import pygame

from codigo.coletaveis import Agua, Alimento, AguaCaatinga, KitPrimeirosSocorros
from codigo.configuracoes import alturaTela, larguraTela, quadrosPorSegundo
from codigo.efeitos_amazonia import AnimaisTerrestres, CenarioAnimado, EntidadesPerigo
from codigo.efeitos_caatinga import CenarioCaatinga
from codigo.sobrevivencia import Sobrevivencia

pastaRecursos = os.path.join(os.path.dirname(__file__), "..", "recursos")

caminhoFundo = os.path.join(pastaRecursos, "fundos", "amazonia.png")

caminhoFundoCaatinga = os.path.join(pastaRecursos, "fundos", "caatinga_fundo.png")

caminhoChaoCaatinga = os.path.join(pastaRecursos, "terreno", "chao_fase_1.png")

caminhoCacto = os.path.join(pastaRecursos, "obstaculos", "cacto_01.png")


class FaseAmazonia:
    """fase da amazonia (rio seco + queimadas)"""

    camera = 0   # fase de tela única, câmera parada(por enquanto) dps vai ser uma fase maior com scroll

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
    """primeira fase: caatinga (estilo mario, com começo e fim).

    O personagem começa com 0% de hidratação e a vida vai caindo até ele
    pegar todas as garrafas. Com 100% de hidratação a porta de saída libera.
    Cactos tiram vida. As regras de hidratação ficam em codigo/sobrevivencia.py"""

    comprimento = 4300             # tamanho da fase em px (a tela continua 960x540)
    alturaChao = 500
    danoCacto = 15
    hitboxCacto = (24, 55)         # (largura, altura) da área do cacto que machuca
    # centro (x) de cada cacto, todos no chão. nenhum fica embaixo de plataforma
    posicoesCactos = (300, 730, 1000, 1850, 2200, 2380, 2800, 3040, 3200, 3500, 3830)
    posicaoPorta = (4160, 436, 50, 64)
    # a energia (jogador.energia) não vale aqui: nesta fase só contam vida e hidratação.
    # Se quiser a energia de volta é só trocar pra True
    usaEnergia = False

    def __init__(self):
        self.largura = self.comprimento
        self.altura = alturaTela
        self.pontoInicial = (80, 430)
        self.camera = 0                      # x do mundo que fica na borda esquerda da tela
        self.sobrevivencia = Sobrevivencia()
        self.cenario = CenarioCaatinga()     # fundo animado (efeitos_caatinga.py)
        self._tempo = 0.0

        # chão em blocos, os espaços entre eles são os buracos
        self._chao = [
            pygame.Rect(0, 500, 400, 90),
            pygame.Rect(480, 500, 300, 90),
            pygame.Rect(850, 500, 350, 90),
            pygame.Rect(1270, 500, 350, 90),
            pygame.Rect(1700, 500, 300, 90),
            pygame.Rect(2080, 500, 380, 90),
            pygame.Rect(2540, 500, 300, 90),
            pygame.Rect(2920, 500, 360, 90),
            pygame.Rect(3360, 500, 300, 90),
            pygame.Rect(3740, 500, 560, 90),
        ]
        # plataformas no ar (a de 1500 é a mais alta, sobe pela de 1330)
        self._flutuantes = [
            pygame.Rect(540, 410, 120, 20),
            pygame.Rect(1330, 410, 110, 20),
            pygame.Rect(1500, 330, 110, 20),
            pygame.Rect(2620, 410, 120, 20),
        ]
        self.plataformas = self._chao + self._flutuantes

        larguraCacto, alturaCacto = self.hitboxCacto
        self.cactos = [pygame.Rect(x - larguraCacto // 2, self.alturaChao - alturaCacto, larguraCacto, alturaCacto)
                       for x in self.posicoesCactos]
        self.porta = pygame.Rect(*self.posicaoPorta)

        # (a posição é o centro do item). Ficam 24px acima do chão/plataforma e balançam
        # (igual na Amazônia). A última garrafa fica perto da porta, com o kit do lado
        self.coletaveis = pygame.sprite.Group(
            AguaCaatinga(240, 476),
            AguaCaatinga(600, 386),      # em cima da plataforma
            AguaCaatinga(1555, 306),     # na plataforma mais alta
            AguaCaatinga(2680, 386),     # em cima da plataforma
            AguaCaatinga(3960, 476),     # última: completa os 100%
            KitPrimeirosSocorros(4040, 476),
        )
        self._ganhoPorGarrafa = 100 / sum(1 for item in self.coletaveis if item.tipo == "agua")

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
        self._imagensFlutuantes = []
        self._cacto = None
        self._portaFechada = None
        self._portaAberta = None
        self._imagensItens = {}

    # lógica
    def atualizar(self, jogador):
        dt = 1 / quadrosPorSegundo
        self._tempo += dt
        self.cenario.atualizar(dt)
        jogador.atualizar(self.plataformas, self.largura)

        if not self.usaEnergia:
            jogador.energia = jogador.energiaMax
            jogador.fadiga = False

        # caiu no buraco: morre direto (o Jogo mostra a tela de morte)
        if jogador.rect.top > self.altura:
            jogador.vida = 0.0

        for cacto in self.cactos:
            if jogador.rect.colliderect(cacto):
                if jogador.sofrerDano(self.danoCacto):
                    self._empurrar(jogador, cacto)
                break

        for item in pygame.sprite.spritecollide(jogador, self.coletaveis, True):
            item.aplicar(jogador)             # o kit devolve vida aqui dentro
            if item.tipo == "agua":
                restantes = sum(1 for outro in self.coletaveis if outro.tipo == "agua")
                self.sobrevivencia.beberAgua(self._ganhoPorGarrafa, ultima=restantes == 0)

        self.sobrevivencia.atualizar(jogador, dt)
        self.camera = max(0, min(jogador.rect.centerx - larguraTela // 2, self.comprimento - larguraTela))

    @staticmethod
    def _empurrar(jogador, cacto):
        """joga o personagem pra trás do cacto e dá um pulinho"""
        if jogador.rect.centerx < cacto.centerx:
            jogador.rect.right = cacto.left - 6
        else:
            jogador.rect.left = cacto.right + 6
        jogador.posicao.x = jogador.rect.x
        jogador.velocidadeY = -6
        jogador.noChao = False
        jogador.pulou = True
        jogador.animador.tocar("pulando", reiniciar=True, inicio=1)

    def concluida(self, jogador):
        """passa de fase: 100% de hidratação (porta liberada) e chegou na porta"""
        return self.sobrevivencia.hidratado and jogador.rect.colliderect(self.porta)

    # desenho
    def _refazerCache(self, escala):
        self._escalaCache = escala
        if self._fundoOriginal:
            tamanho = (round(larguraTela * escala), round(alturaTela * escala))
            self._fundo = pygame.transform.smoothscale(self._fundoOriginal, tamanho)
        self._imagensChao = [
            pygame.transform.smoothscale(self._chaoOriginal, (round(p.w * escala), round(p.h * escala)))
            for p in self._chao
        ]
        self._imagensFlutuantes = [_criarPlataforma(p.w, p.h, escala) for p in self._flutuantes]
        self._cacto = pygame.transform.smoothscale(self._cactoOriginal, (round(80 * escala), round(120 * escala)))
        self._portaFechada = _criarPorta(self.porta.w, self.porta.h, escala, aberta=False)
        self._portaAberta = _criarPorta(self.porta.w, self.porta.h, escala, aberta=True)
        self._imagensItens = {}

    def _imagemItem(self, item, escala):
        chave = type(item)
        if chave not in self._imagensItens:
            largura, altura = item.imagem.get_size()
            # scale (nearest-neighbor) mantém o sprite pixel art nítido, igual na Amazônia
            self._imagensItens[chave] = pygame.transform.scale(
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
        self.cenario.desenharFundo(superficie, escala, deslocamento, camera)

        # chão
        for plataforma, imagem in zip(self._chao, self._imagensChao):
            x = plataforma.x - camera
            if x + plataforma.w > 0 and x < larguraTela:
                superficie.blit(imagem, (deslocamentoX + round(x * escala),
                                         deslocamentoY + round((plataforma.y - 25) * escala)))

        # plataformas no ar
        for plataforma, imagem in zip(self._flutuantes, self._imagensFlutuantes):
            x = plataforma.x - camera
            if x + plataforma.w > 0 and x < larguraTela:
                superficie.blit(imagem, (deslocamentoX + round(x * escala),
                                         deslocamentoY + round((plataforma.y - 4) * escala)))

        # porta de saída (acesa quando libera)
        x = self.porta.x - camera
        if -100 < x < larguraTela:
            imagem = self._portaAberta if self.sobrevivencia.hidratado else self._portaFechada
            superficie.blit(imagem, (deslocamentoX + round(x * escala),
                                     deslocamentoY + round(self.porta.y * escala)))

        # cactos 
        for cacto in self.cactos:
            x = cacto.centerx - 30 - camera
            if -60 < x < larguraTela:
                superficie.blit(self._cacto, (deslocamentoX + round(x * escala),
                                              deslocamentoY + round((self.alturaChao - 110) * escala)))

        # itens flutuando (balançam pra cima e pra baixo, cada um em uma fase)
        for item in self.coletaveis:
            xItem = item.rect.x - camera
            if xItem + item.rect.w < -40 or xItem > larguraTela + 40:
                continue
            imagem = self._imagemItem(item, escala)
            flutuacao = math.sin(self._tempo * 3.5 + item.rect.x * 0.05) * 3.0
            superficie.blit(imagem, (deslocamentoX + round(xItem * escala),
                                     deslocamentoY + round((item.rect.y + flutuacao) * escala)))

        # poeira passando por cima de tudo
        self.cenario.desenharPoeira(superficie, escala, deslocamento, camera)


def _criarPorta(largura, altura, escala, aberta):
    """Porta em arco de pixel art, com contorno escuro e pixels maiores."""

    # Desenha em resolução reduzida para criar pixels maiores
    larguraBase = max(1, round(largura * escala / 2))
    alturaBase = max(1, round(altura * escala / 2))

    superficie = pygame.Surface(
        (larguraBase, alturaBase),
        pygame.SRCALPHA)

    w, h = superficie.get_size()

    contorno = (30, 20, 18)
    barro = (166, 91, 55)
    madeira = (112, 70, 43)
    madeiraClara = (145, 96, 57)
    dourado = (255, 190, 65)

    # Estrutura externa da porta
    pygame.draw.rect(superficie, contorno,(1, 5, w - 2, h - 5))
    pygame.draw.ellipse(superficie, contorno,(1, 0, w - 2, w))

    # Moldura de barro
    pygame.draw.rect(superficie, barro,(3, 7, w - 6, h - 7))
    pygame.draw.ellipse(superficie, barro,(3, 2, w - 6, w - 2))

    # Borda interna escura
    pygame.draw.rect(superficie, contorno,
        (5, 10, w - 10, h - 10))
    pygame.draw.ellipse(superficie, contorno,(5, 5, w - 10, w - 5))

    # Interior da porta
    if aberta:
        pygame.draw.rect(superficie, (255, 177, 65),(7, 12, w - 14, h - 12))
        pygame.draw.ellipse(superficie, (255, 205, 100),(7, 7, w - 14, w - 7))

        # Raios de luz
        for x in range(9, w - 8, 4):
            pygame.draw.line(superficie, (255, 235, 160),(x, 10), (x, h - 3), 1)

        # Porta aberta de lado
        pygame.draw.rect(superficie, madeira,(7, h // 2, 4, h // 2 - 2))
    else:
        pygame.draw.rect(superficie, madeira,(7, 12, w - 14, h - 12))
        pygame.draw.ellipse(superficie, madeira,(7, 7, w - 14, w - 7))

        # Tábuas verticais
        for x in range(10, w - 8, 5):
            pygame.draw.line(superficie, madeiraClara,(x, 12), (x, h - 3), 1)
            

        # Faixas de metal
        for y in (h // 2, h - 9):
            pygame.draw.rect(superficie, (65, 65, 75),(6, y, w - 12, 2))

        # Cadeado
        pygame.draw.rect(superficie, contorno,(w // 2 - 3, h // 2 - 5, 7, 9))
        pygame.draw.rect(superficie, dourado,(w // 2 - 2, h // 2 - 4, 5, 7))

    # quadrado decorativo no topo
    pygame.draw.rect(superficie, (255, 195, 65),(w // 2 - 2, 2, 5, 5))

    # Amplia sem suavizar, preservando os pixels grandes
    tamanhoFinal = (max(1, round(largura * escala)),max(1, round(altura * escala)))

    return pygame.transform.scale(superficie, tamanhoFinal)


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