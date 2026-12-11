import math
import os
import random

import pygame

from codigo.amazonia.boss_tupa import ChuvaBolasFogo, TupaAcu, desenharAvisoBoss
from codigo.coletaveis import Agua, Alimento, AguaCaatinga, KitPrimeirosSocorros, Particula, TextoFlutuante
from codigo.configuracoes import alturaTela, larguraTela, quadrosPorSegundo
from codigo.amazonia.efeitos_amazonia import AnimaisTerrestres, CenarioAnimado, EntidadesPerigo
from codigo.caatinga import terreno_caatinga
from codigo.caatinga.efeitos_caatinga import CenarioCaatinga
from codigo.caatinga.terreno_caatinga import Calango
from codigo.caatinga.sobrevivencia_caatinga import Sobrevivencia
from codigo import audio
from codigo.telas import interface as telas
from codigo.pampa import perigos_pampa, agua_pampa
from codigo.pampa import efeitos_pampa
from codigo.pampa import plataformas_pampa

pastaRecursos = os.path.join(os.path.dirname(__file__), "..", "recursos")

caminhoFundo = os.path.join(pastaRecursos, "fundos", "amazonia.png")

caminhoFundoCaatinga = os.path.join(pastaRecursos, "fundos", "caatinga_fundo.png")

caminhoChaoCaatinga = os.path.join(pastaRecursos, "terreno", "chao_fase_1.png")

caminhoCacto = os.path.join(os.path.dirname(__file__), "caatinga", "caatinga_imgs", "cacto_01.png")


pastaPampa = os.path.join(os.path.dirname(__file__), "pampa")

pastaRecursos = os.path.join(os.path.dirname(os.path.dirname(__file__)), "recursos")
caminhoFundoPampa = os.path.join(pastaRecursos, "fundos", "fundo_pampa.png")


class FaseAmazonia:
    """fase da amazonia (rio seco + queimadas)"""

    camera = 0

    def __init__(self):
        self.largura = larguraTela
        self.altura = alturaTela
        self.pontoInicial = (50, 432)

        self.plataformas = [
            pygame.Rect(0, 500, 960, 40),
            pygame.Rect(168, 412, 96, 24),
            pygame.Rect(310, 290, 72, 24),
            pygame.Rect(464, 376, 120, 24),
            pygame.Rect(640, 224, 96, 24),
            pygame.Rect(790, 392, 96, 24),
        ]

        self.coletaveis = pygame.sprite.Group(
            Agua(140, 476),
            Agua(216, 388),
            Alimento(524, 352),
            KitPrimeirosSocorros(838, 368),
        )
        self.efeitosColeta = pygame.sprite.Group()
        self._sorteioFase = random.Random(2026)
        self._proximaPlataformaX = 960
        self._ultimoColetavelX = 838
        self._indiceColetavel = 0
        self._indiceAltura = 0
        self._arvores = []
        self._fogosArvores = []
        self._jatosAgua = []
        self.fogosApagados = 0
        self.metaFogos = 10
        self.bossLiberado = False
        self.boss = None
        self.chuvaFogo = ChuvaBolasFogo()
        self._avisoBossTempo = None
        self._avisoBossDuracao = 1.5
        self._timerAguaBoss = 0.0
        for idx, plat in enumerate(self.plataformas[1:]):
            self._registrarArvoreParaPlataforma(plat, idx)
        self._gerarTrechoPlataformasAte(2800)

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
        self._cacheArvores = {}
        self._quadrosFogo = []
        self._quadrosJato = []
        self._imagensItens = {}

    def _registrarArvoreParaPlataforma(self, plat, indice):
        """Associa uma árvore alta amazônica a cada galho-plataforma (alternando fogo no topo e na base)."""
        largTronco = 32 if indice % 2 == 0 else 38
        # Alterna o lado do tronco para o galho parecer nascer da árvore
        if indice % 2 == 0:
            xTronco = plat.left - largTronco // 2 + 4
        else:
            xTronco = plat.right - largTronco // 2 - 4
        yTopoCopa = max(12, plat.y - (115 + (indice % 3) * 20))
        variante = indice % 3
        self._arvores.append((xTronco, yTopoCopa, largTronco, variante))
        if indice % 2 == 1:
            emCima = ((indice // 2) % 2 == 1)
            if emCima:
                yBaseFogo = plat.y + 4
                xFogo = plat.centerx
                rectFogo = pygame.Rect(xFogo - 22, yBaseFogo - 62, 44, 62)
            else:
                yBaseFogo = 496
                xFogo = xTronco + largTronco // 2
                rectFogo = pygame.Rect(xTronco - 12, 426, largTronco + 24, 68)
            self._fogosArvores.append({
                "rect": rectFogo,
                "x": xFogo,
                "y": yBaseFogo,
                "ativo": True,
                "fase": indice * 0.85,
            })

    def _ativarBoss(self, jogador):
        """Ativa o boss Tupã-Açu e a chuva de bolas de fogo ao atingir 15 fogos apagados."""
        self.bossLiberado = True
        if self.boss is None:
            self.boss = TupaAcu(jogador.rect.centerx + 360)
            self._avisoBossTempo = 0.0
            self._timerAguaBoss = 0.0
            # Garante cantis de água extras na arena do boss
            for ox in (120, 260):
                self.coletaveis.add(Agua(jogador.rect.centerx + ox, 476))

    def usarCantil(self, jogador):
        """Usa o cantil de água (Shift) para apagar o fogo das árvores próximas."""
        if jogador.inventario.contar("agua") <= 0:
            self.efeitosColeta.add(
                TextoFlutuante((jogador.rect.centerx, jogador.rect.top - 10), "Sem água!", (255, 190, 90))
            )
            return

        self._jatosAgua.append({
            "x": jogador.rect.centerx,
            "y": jogador.rect.centery - 6,
            "dir": jogador.direcao,
            "tempo": 0.0,
            "duracao": 0.28,
        })

        alcanceX = jogador.rect.centerx if jogador.direcao > 0 else jogador.rect.centerx - 165
        alcance = pygame.Rect(alcanceX, jogador.rect.top - 95, 165, 185)
        apagouAlgum = False
        for fogo in self._fogosArvores:
            if fogo["ativo"] and alcance.colliderect(fogo["rect"]):
                fogo["ativo"] = False
                apagouAlgum = True
                self.fogosApagados += 1
                for _ in range(14):
                    self.efeitosColeta.add(Particula((fogo["x"], fogo["y"] - 28), (110, 210, 255)))
                self.efeitosColeta.add(
                    TextoFlutuante((fogo["x"], fogo["y"] - 64), "Fogo apagado!", (130, 230, 255))
                )
        if self.boss is not None and not self.boss.derrotado and alcance.colliderect(self.boss.rect):
            if self.boss.sofrerDano(10.0, self.efeitosColeta):
                apagouAlgum = True
        if apagouAlgum:
            jogador.inventario.consumir("agua", 1)
            if self.fogosApagados >= self.metaFogos and not self.bossLiberado:
                self._ativarBoss(jogador)

    def _gerarTrechoPlataformasAte(self, xLimite):
        """Gera colisores alternando alturas e espalha os coletáveis pelo mapa."""
        tipos = (Agua, Alimento, KitPrimeirosSocorros)
        alturasAlternadas = (410, 310, 225, 365, 260, 395, 290, 205)
        while self._proximaPlataformaX < xLimite:
            larguraPlat = self._sorteioFase.choice((84, 96, 114))
            yBase = alturasAlternadas[self._indiceAltura % len(alturasAlternadas)]
            idx = self._indiceAltura
            self._indiceAltura += 1
            px = self._proximaPlataformaX
            novaPlat = pygame.Rect(px, yBase, larguraPlat, 24)
            self.plataformas.append(novaPlat)
            self._registrarArvoreParaPlataforma(novaPlat, idx)

            if idx % 2 == 0 and px - self._ultimoColetavelX >= 340:
                itemX = px + larguraPlat // 2
                itemY = yBase - 24
                itemRect = pygame.Rect(itemX - 16, itemY - 16, 32, 32)
                temFogoPerto = any(
                    f["ativo"] and itemRect.colliderect(f["rect"].inflate(24, 24))
                    for f in self._fogosArvores
                )
                if not temFogoPerto:
                    tipoItem = tipos[self._indiceColetavel % len(tipos)]
                    self._indiceColetavel += 1
                    self.coletaveis.add(tipoItem(itemX, itemY))
                    self._ultimoColetavelX = itemX

            self._proximaPlataformaX = px + larguraPlat + self._sorteioFase.randint(95, 165)

    def atualizar(self, jogador):
        dt = 1.0 / quadrosPorSegundo
        self._tempo += dt
        self.cenarioAnimado.atualizar(dt)
        self.animaisTerrestres.atualizar(dt, self.cameraX, self.largura)
        self.entidadesPerigo.atualizar(dt, self.cameraX, self.largura)
        self._gerarTrechoPlataformasAte(self.cameraX + self.largura + 700)

        self.plataformas[0].width = max(self.largura, jogador.rect.right + self.largura)
        jogador.atualizar(self.plataformas, None)

        for ent in self.entidadesPerigo.entidades:
            if jogador.rect.colliderect(ent.rect):
                jogador.sofrerDano(20.0)

        for fogo in self._fogosArvores:
            if fogo["ativo"] and jogador.rect.colliderect(fogo["rect"]):
                jogador.sofrerDano(15.0)

        for jato in self._jatosAgua:
            jato["tempo"] += dt
        self._jatosAgua = [j for j in self._jatosAgua if j["tempo"] < j["duracao"]]

        if jogador.rect.top > self.altura:
            jogador.vida = 0.0

        self.camera = max(0.0, jogador.rect.centerx - self.largura / 2)
        self.cameraX = self.camera
        self._offsetFundo = self.camera * 0.4

        self.coletaveis.update(dt)
        self.efeitosColeta.update(dt)

        for item in pygame.sprite.spritecollide(jogador, self.coletaveis, False):
            if not item.coletado:
                item.aplicar(jogador, self.efeitosColeta)

        if self._avisoBossTempo is not None:
            self._avisoBossTempo += dt
            if self._avisoBossTempo >= self._avisoBossDuracao:
                self._avisoBossTempo = None

        if self.bossLiberado and self.boss is not None and not self.boss.derrotado:
            invocando = self.boss.atualizar(dt, jogador, self.cameraX)
            self.chuvaFogo.atualizar(dt, self.cameraX, jogador, self.efeitosColeta, intensidadeExtra=invocando)

            # Maior incidência de cantis de água durante a luta contra o boss
            self._timerAguaBoss += dt
            if self._timerAguaBoss >= 3.2:
                self._timerAguaBoss = 0.0
                aguasVisiveis = sum(
                    1 for item in self.coletaveis
                    if not item.coletado and item.tipo == "agua"
                    and self.cameraX - 80 <= item.rect.centerx <= self.cameraX + self.largura + 80
                )
                if aguasVisiveis < 3:
                    ax = round(self.cameraX + self._sorteioFase.randint(100, self.largura - 180))
                    self.coletaveis.add(Agua(ax, 476))

    def concluida(self, jogador):
        return self.boss is not None and self.boss.derrotado

    def irParaFim(self, jogador):
        """Posiciona o jogador próximo ao fim da fase da Amazônia com 15 fogos apagados."""
        self.fogosApagados = self.metaFogos
        if jogador.inventario.contar("agua") == 0:
            jogador.inventario.adicionar("agua", 5)
        jogador.renascer(2400, 432)
        self.plataformas[0].width = max(self.largura, jogador.rect.right + self.largura)
        self.camera = max(0.0, jogador.rect.centerx - self.largura / 2)
        self.cameraX = self.camera
        self._offsetFundo = self.camera * 0.4
        self._ativarBoss(jogador)

    def _refazerCache(self, escala):
        """só refaz as imagens se a escala mudar, senao fica lento"""
        self._escalaCache = escala
        tamanhoFundo = (round(self._larguraFundo * escala), round(self.altura * escala))
        self._fundo = pygame.transform.scale(self._fundoOriginal, tamanhoFundo)
        self._chaoTile = _criarChaoRepetivel(escala)
        self._cachePlataformas = {}
        self._cacheArvores = {}
        self._quadrosFogo = _criarQuadrosFogo(escala)
        self._quadrosJato = _criarQuadrosJatoAgua(escala)
        self._imagensItens = {}

    def _imagemPlataforma(self, plataforma, escala):
        chave = (plataforma.w, plataforma.h)
        if chave not in self._cachePlataformas:
            self._cachePlataformas[chave] = _criarGalhoAmazonia(plataforma.w, plataforma.h, escala)
        return self._cachePlataformas[chave]

    def _imagemArvore(self, largTronco, alturaTotal, escala, variante=0):
        chave = (largTronco, alturaTotal, variante)
        if chave not in self._cacheArvores:
            self._cacheArvores[chave] = _criarArvoreAmazonia(largTronco, alturaTotal, escala, variante)
        return self._cacheArvores[chave]

    def _imagemItem(self, item, escala):
        chave = type(item)
        if chave not in self._imagensItens:
            largura, altura = item.imagem.get_size()
            self._imagensItens[chave] = pygame.transform.scale(
                item.imagem, (round(largura * escala), round(altura * escala))
            )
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

        larguraBloco = self._fundo.get_width()
        deslocFundoPx = round(self._offsetFundo * escala) % larguraBloco
        xTela = deslocamentoX - deslocFundoPx
        while xTela < deslocamentoX + larguraVisivel:
            superficie.blit(self._fundo, (xTela, deslocamentoY))
            xTela += larguraBloco

        self.cenarioAnimado.desenhar(superficie, escala, deslocamento, self._offsetFundo % self._larguraFundo)

        # Árvores altas amazônicas sustentando os galhos
        for xTronco, yTopoCopa, largTronco, variante in self._arvores:
            xTelaArvore = xTronco - self.cameraX
            if xTelaArvore + largTronco + 110 < -40 or xTelaArvore - 110 > self.largura + 40:
                continue
            alturaTotal = 500 - yTopoCopa
            imgArvore, offsetX = self._imagemArvore(largTronco, alturaTotal, escala, variante)
            posArvore = (
                deslocamentoX + round((xTelaArvore - offsetX) * escala),
                deslocamentoY + round(yTopoCopa * escala),
            )
            superficie.blit(imgArvore, posArvore)

        # Fogo animado em algumas árvores (apagável com Shift + cantil de água)
        for fogo in self._fogosArvores:
            if not fogo["ativo"]:
                continue
            fx = fogo["x"] - self.cameraX
            if fx < -60 or fx > self.largura + 60:
                continue
            self._desenharFogoArvore(superficie, escala, deslocamentoX, deslocamentoY, fx, fogo["y"], fogo["fase"])

        tileW = self._chaoTile.get_width()
        chaoTelaY = deslocamentoY + round(500 * escala)
        deslocChaoPx = round(self.cameraX * escala) % tileW
        xChao = deslocamentoX - deslocChaoPx
        while xChao < deslocamentoX + larguraVisivel:
            superficie.blit(self._chaoTile, (xChao, chaoTelaY))
            xChao += tileW

        self.animaisTerrestres.desenhar(superficie, escala, deslocamento, self.cameraX, self.largura)
        self.entidadesPerigo.desenhar(superficie, escala, deslocamento, self.cameraX, self.largura)

        for plataforma in self.plataformas[1:]:
            xPlataforma = plataforma.x - self.cameraX
            if xPlataforma + plataforma.w < -40 or xPlataforma > self.largura + 40:
                continue
            imagem = self._imagemPlataforma(plataforma, escala)
            posPlat = (
                deslocamentoX + round(xPlataforma * escala),
                deslocamentoY + round((plataforma.y - 4) * escala),
            )
            superficie.blit(imagem, posPlat)

        for item in self.coletaveis:
            xItem = item.rect.x - self.cameraX
            if xItem + item.rect.w < -40 or xItem > self.largura + 40:
                continue
            if item.coletado:
                w, h = item.imagem.get_size()
                tam = (max(1, round(w * escala)), max(1, round(h * escala)))
                imagem = pygame.transform.scale(item.imagem, tam)
                flutuacao = 0.0
            else:
                imagem = self._imagemItem(item, escala)
                flutuacao = math.sin(self._tempo * 3.5 + item.rect.x * 0.05) * 3.0
            posItem = (
                deslocamentoX + round(xItem * escala),
                deslocamentoY + round((item.rect.y + flutuacao) * escala),
            )
            superficie.blit(imagem, posItem)

        for efeito in self.efeitosColeta:
            xEf = efeito.rect.x - self.cameraX
            if -60 <= xEf <= self.largura + 60:
                w, h = efeito.imagem.get_size()
                tamEf = (max(1, round(w * escala)), max(1, round(h * escala)))
                imgEf = pygame.transform.scale(efeito.imagem, tamEf)
                posEf = (
                    deslocamentoX + round(xEf * escala),
                    deslocamentoY + round(efeito.rect.y * escala),
                )
                superficie.blit(imgEf, posEf)

        # Jato de água em pixel art do cantil ao pressionar Shift
        for jato in self._jatosAgua:
            prog = jato["tempo"] / jato["duracao"]
            idxJato = min(len(self._quadrosJato) - 1, int(prog * len(self._quadrosJato)))
            imgJato = self._quadrosJato[idxJato]
            if jato["dir"] < 0:
                imgJato = pygame.transform.flip(imgJato, True, False)
            jx = jato["x"] - self.cameraX
            px = deslocamentoX + round((jx + (10 if jato["dir"] > 0 else -10)) * escala)
            if jato["dir"] < 0:
                px -= imgJato.get_width()
            py = deslocamentoY + round(jato["y"] * escala) - imgJato.get_height() // 2
            superficie.blit(imgJato, (px, py))

        if self.boss is not None and not self.boss.derrotado:
            self.boss.desenhar(superficie, escala, deslocamento, self.cameraX)
        if self.bossLiberado and (self.boss is None or not self.boss.derrotado):
            self.chuvaFogo.desenhar(superficie, escala, deslocamento, self.cameraX)
        if self._avisoBossTempo is not None:
            desenharAvisoBoss(superficie, escala, deslocamento, self._avisoBossTempo, self._avisoBossDuracao)

        superficie.set_clip(clipAnterior)

    def _desenharFogoArvore(self, superficie, escala, deslocX, deslocY, fx, fy, fase):
        idx = int(self._tempo * 9.0 + fase * 2.0) % len(self._quadrosFogo)
        imgFogo = self._quadrosFogo[idx]
        px = deslocX + round(fx * escala) - imgFogo.get_width() // 2
        py = deslocY + round(fy * escala) - imgFogo.get_height()
        superficie.blit(imgFogo, (px, py))


def _criarFundoContinuo(fundo):
    """Cria uma continuação contínua com interpolação cosseno na junção das árvores."""
    w, h = fundo.get_size()
    sobreposicao = 52
    larguraLoop = w - sobreposicao
    continuo = pygame.Surface((larguraLoop, h)).convert()
    continuo.blit(fundo, (0, 0), pygame.Rect(0, 0, larguraLoop, h))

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


def _escalarFundoContinuo(fundoOriginal, larguraFinal, alturaFinal):
    """Escala um fundo contínuo com padding horizontal para evitar linhas pretas nas bordas."""
    wOrig, hOrig = fundoOriginal.get_size()
    pad = min(8, wOrig // 4)
    acolchoado = pygame.Surface((wOrig + 2 * pad, hOrig)).convert()
    acolchoado.blit(fundoOriginal, (0, 0), pygame.Rect(wOrig - pad, 0, pad, hOrig))
    acolchoado.blit(fundoOriginal, (pad, 0))
    acolchoado.blit(fundoOriginal, (pad + wOrig, 0), pygame.Rect(0, 0, pad, hOrig))

    escalaX = larguraFinal / wOrig
    padEscalado = round(pad * escalaX)
    larguraTotal = larguraFinal + 2 * padEscalado
    escalado = pygame.transform.smoothscale(acolchoado, (larguraTotal, alturaFinal))
    return escalado.subsurface(pygame.Rect(padEscalado, 0, larguraFinal, alturaFinal)).copy()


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

    tamTile = (max(1, round(48 * escala)), max(1, round(42 * escala)))
    return pygame.transform.scale(base, tamTile)


def _criarGalhoAmazonia(largura, altura, escala):
    """Desenha um galho de árvore amazônica em pixel art 2D com musgo e folhas."""
    wPx = max(16, round(largura / 2))
    hPx = max(12, round((altura + 10) / 2))
    surf = pygame.Surface((wPx, hPx), pygame.SRCALPHA)

    contorno = (32, 22, 14)
    cascaEscura = (62, 36, 20)
    casca = (98, 60, 32)
    cascaClara = (136, 88, 48)
    folhaSombra = (24, 98, 46)
    folha = (47, 168, 79)
    folhaLuz = (140, 224, 99)

    # Corpo amadeirado do galho
    yTronco = 3
    hTronco = max(6, hPx - 6)
    pygame.draw.rect(surf, contorno, (0, yTronco, wPx, hTronco), border_radius=3)
    pygame.draw.rect(surf, casca, (1, yTronco + 1, wPx - 2, hTronco - 2), border_radius=2)
    pygame.draw.rect(surf, cascaClara, (2, yTronco + 1, wPx - 4, 2))
    pygame.draw.rect(surf, cascaEscura, (2, yTronco + hTronco - 3, wPx - 4, 2))

    # Textura de nós e veios da madeira
    for x in range(5, wPx - 6, 9):
        pygame.draw.line(surf, cascaEscura, (x, yTronco + 3), (x + 4, yTronco + 3), 1)
        if x + 3 < wPx - 3:
            surf.set_at((x + 2, yTronco + hTronco // 2), cascaClara)

    # Musgo e tufos de folhas no topo do galho
    pygame.draw.rect(surf, contorno, (1, 0, wPx - 2, 5), border_radius=2)
    pygame.draw.rect(surf, folhaSombra, (2, 1, wPx - 4, 3))
    pygame.draw.rect(surf, folha, (2, 1, wPx - 4, 2))
    for x in range(2, wPx - 4, 5):
        pygame.draw.rect(surf, folhaLuz, (x, 1, 3, 1))
        if x % 10 == 2 and yTronco + hTronco < hPx:
            # Pequenos cipós / folhas pendentes sob o galho
            pygame.draw.line(surf, folhaSombra, (x + 1, yTronco + hTronco - 1),
                             (x + 1, min(hPx - 1, yTronco + hTronco + 2)), 1)
            surf.set_at((x + 1, min(hPx - 1, yTronco + hTronco + 1)), folha)

    tamanhoFinal = (max(1, round(largura * escala)), max(1, round((altura + 10) * escala)))
    return pygame.transform.scale(surf, tamanhoFinal)


def _criarArvoreAmazonia(largTronco, alturaTotal, escala, variante=0):
    """Desenha uma árvore alta amazônica orgânica com tronco afilado, sapopembas, cipós e copa detalhada."""
    extraLado = 62
    largTotal = largTronco + 2 * extraLado
    wPx = max(56, round(largTotal / 2))
    hPx = max(60, round(alturaTotal / 2))
    surf = pygame.Surface((wPx, hPx), pygame.SRCALPHA)

    contorno = (24, 17, 12)
    cascaEscura = (52, 30, 16)
    casca = (90, 52, 26) if variante != 1 else (82, 48, 26)
    cascaMedia = (116, 70, 38)
    cascaClara = (150, 98, 54)
    folhaEscura = (16, 66, 32)
    folhaSombra = (24, 98, 46)
    folha = (47, 168, 79) if variante != 2 else (42, 158, 74)
    folhaViva = (82, 204, 94)
    folhaLuz = (154, 232, 108)
    florVermelha = (230, 57, 70)
    florAmarela = (255, 209, 102)
    florRoxa = (196, 92, 214)

    cx = wPx // 2
    tBase = max(11, round(largTronco / 2) + 3)
    tTopo = max(7, round(tBase * 0.58))
    yTopoTronco = min(hPx - 26, 38)
    dirCurva = 1.0 if variante % 2 == 0 else -1.0

    # Tronco orgânico afilado com leve sinuosidade e sapopembas na base
    pontosEsq = []
    pontosDir = []
    passos = max(14, (hPx - yTopoTronco) // 4)
    for i in range(passos + 1):
        frac = i / passos
        y = round(yTopoTronco + frac * (hPx - yTopoTronco))
        curva = math.sin(frac * math.pi) * 3.0 * dirCurva
        meiaLarg = (tTopo + (tBase - tTopo) * (frac ** 1.35)) / 2
        if frac > 0.80:
            meiaLarg += ((frac - 0.80) / 0.20) ** 1.6 * 8.5
        pontosEsq.append((round(cx + curva - meiaLarg), y))
        pontosDir.append((round(cx + curva + meiaLarg), y))

    poligonoTronco = pontosEsq + list(reversed(pontosDir))
    pygame.draw.polygon(surf, contorno, poligonoTronco)

    poligonoInterno = [(x + 1, y) for x, y in pontosEsq] + [(x - 1, y) for x, y in reversed(pontosDir)]
    pygame.draw.polygon(surf, casca, poligonoInterno)

    faixaClara = [(x + 2, y) for x, y in pontosEsq] + [
        (round((xe + xd) / 2), y) for (xe, y), (xd, _) in reversed(list(zip(pontosEsq, pontosDir)))
    ]
    pygame.draw.polygon(surf, cascaMedia, faixaClara)

    faixaSombra = [
        (round(xd - max(2, (xd - xe) * 0.30)), y) for (xe, y), (xd, _) in zip(pontosEsq, pontosDir)
    ] + [(x - 1, y) for x, y in reversed(pontosDir)]
    pygame.draw.polygon(surf, cascaEscura, faixaSombra)

    # Veios da casca, nós e musgo subindo pelo tronco
    for y in range(yTopoTronco + 4, hPx - 5, 6):
        frac = (y - yTopoTronco) / max(1, hPx - yTopoTronco)
        curva = math.sin(frac * math.pi) * 3.0 * dirCurva
        vx = round(cx + curva - tTopo * 0.20)
        pygame.draw.line(surf, cascaClara, (vx, y), (vx, min(hPx - 3, y + 4)), 1)
        pygame.draw.line(surf, cascaEscura, (vx + 3, y + 2), (vx + 3, min(hPx - 3, y + 5)), 1)
        if y % 12 == 0:
            mx = round(cx + curva - tTopo * 0.38)
            pygame.draw.rect(surf, folhaSombra, (mx, y, 3, 3))
            surf.set_at((mx, y), folhaLuz)

    # Galhos principais e secundários saindo do topo do tronco
    for dx, dy in ((-18, -10), (18, -11), (-10, -15), (10, -15)):
        p0 = (cx, yTopoTronco + 4)
        p1 = (cx + dx, max(8, yTopoTronco + dy))
        pygame.draw.line(surf, contorno, p0, p1, 5)
        pygame.draw.line(surf, casca, p0, p1, 3)

    # Cipós sinuosos com folhas pendurados da copa
    for ox, comp, fase in ((-24, 28, 0.0), (-13, 36, 1.4), (12, 30, 2.7), (23, 24, 4.1)):
        yIni = yTopoTronco - 2
        yFim = min(hPx - 10, yIni + comp)
        for vy in range(yIni, yFim):
            vx = max(2, min(wPx - 3, round(cx + ox + math.sin(vy * 0.25 + fase) * 1.6)))
            surf.set_at((vx, vy), folhaSombra)
            if vy % 4 == 0 and vx + 1 < wPx:
                surf.set_at((vx + 1, vy), folhaViva)

    # Copa amazônica frondosa em múltiplas camadas irregulares (sem cortar o topo)
    largExtraCopa = 3 if variante == 1 else 0
    clusters = [
        (cx - 24 - largExtraCopa, 30, 13, 10),
        (cx + 24 + largExtraCopa, 30, 13, 10),
        (cx - 16, 23, 16, 12),
        (cx + 16, 23, 16, 12),
        (cx - 7, 18, 17, 11),
        (cx + 8, 19, 16, 11),
        (cx, 14, 19 + largExtraCopa, 11),
    ]
    for kx, ky, rx, ry in clusters:
        pygame.draw.ellipse(surf, contorno, (kx - rx - 1, ky - ry - 1, rx * 2 + 2, ry * 2 + 2))
    for kx, ky, rx, ry in clusters:
        pygame.draw.ellipse(surf, folhaEscura, (kx - rx, ky - ry, rx * 2, ry * 2))
    for kx, ky, rx, ry in clusters:
        pygame.draw.ellipse(surf, folhaSombra, (kx - rx + 1, ky - ry + 1, rx * 2 - 2, max(4, ry * 2 - 3)))
    for kx, ky, rx, ry in clusters:
        pygame.draw.ellipse(surf, folha, (kx - rx + 2, ky - ry + 1, max(4, rx * 2 - 5), max(4, ry * 2 - 6)))
        pygame.draw.ellipse(surf, folhaViva, (kx - rx + 3, ky - ry + 2, max(4, rx * 2 - 8), max(3, ry - 2)))
        pygame.draw.ellipse(surf, folhaLuz, (kx - rx // 2, ky - ry + 2, max(4, rx - 2), max(2, ry // 2)))

    # Flores tropicais e bromélias na copa e no tronco
    corFlor3 = florRoxa if variante == 2 else florVermelha
    for fx, fy, cor in ((cx - 19, 24, florVermelha), (cx + 15, 22, florAmarela),
                        (cx - 3, 14, corFlor3), (cx + 3, yTopoTronco + 11, florAmarela)):
        if 1 <= fx < wPx - 1 and 1 <= fy < hPx - 1:
            surf.set_at((fx, fy), cor)
            surf.set_at((fx + 1, fy), cor)
            surf.set_at((fx, fy + 1), florAmarela if cor != florAmarela else florVermelha)

    tamanhoFinal = (max(1, round(largTotal * escala)), max(1, round(alturaTotal * escala)))
    return pygame.transform.scale(surf, tamanhoFinal), extraLado


def _gradeParaSurfacePixelArt(grade, paleta, larguraFinal, alturaFinal):
    base = pygame.Surface((len(grade[0]), len(grade)), pygame.SRCALPHA)
    for y, linha in enumerate(grade):
        for x, ch in enumerate(linha):
            if ch != ".":
                base.set_at((x, y), paleta[ch])
    return pygame.transform.scale(base, (max(1, larguraFinal), max(1, alturaFinal)))


def _criarQuadrosFogo(escala):
    """Cria 3 quadros pixel art de chama para as árvores da Amazônia."""
    paleta = {
        "k": (48, 18, 12),
        "r": (224, 58, 22),
        "o": (255, 138, 28),
        "y": (255, 214, 68),
        "w": (255, 248, 175),
        "s": (110, 95, 90),
    }
    q1 = [
        "......s.........",
        "........s.......",
        "......k.........",
        ".....krk....k...",
        "....kork...krk..",
        "....koyk..kork..",
        "...kooyok.koyk..",
        "..krrooyokroyk..",
        ".krorooyyrooyrk.",
        ".kroyywwyywoyrk.",
        "krrorwwwwwyyoyrk",
        "kroooywwwwwooyrk",
        "krrrooyyyyooorrk",
        ".kkrrrrrrrrrrkk.",
    ]
    q2 = [
        "........s.......",
        "....s...........",
        ".......k........",
        "..k...krk.......",
        ".krk..kork..k...",
        ".kork.koyk.krk..",
        ".koyokroykkork..",
        "kroyyroyykroyok.",
        "krooywwwwyyoyrk.",
        "krrowwwwwwwoyrk.",
        "kroroywwwwyoorrk",
        "krrrooyyyyooorrk",
        ".krrrrrrrrrrrrk.",
        "..kkkkkkkkkkkk..",
    ]
    q3 = [
        ".....s..........",
        ".........s......",
        "........k.......",
        "....k..krk......",
        "...krk.kork.....",
        "..koyk.koyk..k..",
        "..krokkrooykkrk.",
        ".kroyykrooyykork",
        "kroyywwywoyyoyrk",
        "krrrowwwwwwooyrk",
        "krrooywwwwyoorrk",
        "krrrooyyyyooorrk",
        ".krrrrrrrrrrrrk.",
        "..kkkkkkkkkkkk..",
    ]
    w = round(54 * escala)
    h = round(64 * escala)
    return [_gradeParaSurfacePixelArt(q, paleta, w, h) for q in (q1, q2, q3)]


def _criarQuadrosJatoAgua(escala):
    """Cria 3 quadros pixel art de jato de água do cantil."""
    paleta = {
        "b": (40, 145, 235),
        "c": (105, 205, 255),
        "w": (225, 248, 255),
    }
    q1 = [
        "................",
        "....bb..........",
        ".bbcccb.........",
        "bwwwwwccbb......",
        ".bbcccwwcb......",
        "....bb..........",
        "................",
    ]
    q2 = [
        ".......bb.......",
        "...bbccccbb.....",
        "bbccwwwwwwwccbb.",
        "bwwwwccccccwwwcb",
        "...bbccccbb.....",
        ".......bb.......",
        "................",
    ]
    q3 = [
        "..........bb..c.",
        "......bbccwcbb..",
        "..bbccwwccwcccw.",
        "....bbccccccwccb",
        "......bbccwcbb..",
        "..........bb..c.",
        "................",
    ]
    w = round(128 * escala)
    h = round(52 * escala)
    return [_gradeParaSurfacePixelArt(q, paleta, w, h) for q in (q1, q2, q3)]


class FaseCaatinga:
    """primeira fase: caatinga (estilo mario, com começo e fim).

    O chão e as plataformas agora são desenhados por código (terreno_caatinga.py),
    no mesmo estilo da Amazônia, só que com as cores da Caatinga."""

    comprimento = 5200
    alturaChao = 500
    danoCacto = 15
    posicaoPorta = (5060, 436, 50, 64)
    usaEnergia = False

    # tipo: (largura da imagem, altura da imagem, (largura, altura) da hitbox)
    tiposCacto = {
        "grande": (80, 120, (24, 55)),
        "pequeno": (54, 82, (18, 40)),
    }

    # ilhas de chão (x inicial, x final). Os buracos entre elas matam, então os
    # maiores têm pedras flutuantes no meio.
    ilhasChao = (
        (0, 640),
        (740, 1320),
        (1460, 1900),
        (2060, 2720),
        (2860, 3420),
        (3560, 4180),
        (4320, 5200),
    )

    # plataformas flutuantes (x, y do topo, largura)
    # Os pares/trios deixam um cacto no meio: dá pra ir por cima ou pular por baixo.
    plataformasDef = (
        # entrada: pedra no buraco
        (670, 450, 40),
        # par de lajes com um cactinho no vão
        (780, 400, 100),
        (1070, 400, 100),
        # pedra sobre o buraco
        (1360, 440, 70),
        # pedra sobre o buraco
        (1945, 445, 70),
        # escadinha
        (2130, 410, 90),
        (2250, 380, 90),
        (2370, 355, 110),
        # pedra sobre o buraco
        (2755, 440, 70),
        # laje larga com cacto em cima
        (3180, 410, 200),
        # pedra sobre o buraco
        (3455, 440, 70),
        # par alto: cacto pequeno passa por baixo
        (3860, 360, 90),
        (4040, 360, 90),
        # pedra sobre o buraco
        (4215, 440, 70),
    )

    # cactos (x do centro, tipo, y do chão onde ele nasce)
    cactosDef = (
        (400, "pequeno", 500),
        (975, "pequeno", 500),          # no vão entre as duas lajes
        (1590, "pequeno", 500),         # pareadinho
        (1680, "pequeno", 500),
        (2560, "grande", 500),
        (2980, "pequeno", 500),
        (3120, "grande", 500),
        (3280, "pequeno", 410),         # em cima da laje larga
        (3690, "pequeno", 500),         # pareadinho
        (3775, "pequeno", 500),
        (3995, "pequeno", 500),         # no vão do par alto
        (4470, "grande", 500),
        (4620, "pequeno", 500),
        (4790, "grande", 500),
    )

    # calangos (x inicial, y do chão, x mínimo, x máximo). Ficam longe dos cactos.
    calangosDef = (
        (170, 500, 90, 330),
        (860, 500, 770, 940),
        (2150, 500, 2080, 2480),
        (4880, 500, 4840, 5020),
    )

    def __init__(self):
        self.largura = self.comprimento
        self.altura = alturaTela
        self.pontoInicial = (80, 430)
        self.camera = 0
        self.sobrevivencia = Sobrevivencia()
        self.cenario = CenarioCaatinga()
        self._tempo = 0.0
        self.frames_fase = 0
        self.estado = "jogando"
        self._venceu = False
        self.tela_final = telas.TelaFinal(larguraTela, alturaTela)
        self._reinicia_ant = True

        self._chao = [pygame.Rect(x0, 500, x1 - x0, 90) for x0, x1 in self.ilhasChao]
        self._flutuantes = [pygame.Rect(x, y, w, 20) for x, y, w in self.plataformasDef]
        self.plataformas = self._chao + self._flutuantes

        self.cactos = []
        self._cactoInfo = []
        for x, tipo, yBase in self.cactosDef:
            _, _, (larguraHit, alturaHit) = self.tiposCacto[tipo]
            self.cactos.append(pygame.Rect(x - larguraHit // 2, yBase - alturaHit, larguraHit, alturaHit))
            self._cactoInfo.append((x, tipo, yBase))
        self.porta = pygame.Rect(*self.posicaoPorta)

        self.calangosEmCena = [
            Calango(x, y, xMin, xMax, semente=i) for i, (x, y, xMin, xMax) in enumerate(self.calangosDef)
        ]

        # 5 garrafas (todas precisam ser pegas pra chegar a 100% de hidratação)
        # e vários kits espalhados: a vida cai sozinha sem hidratação e ainda
        # tem cacto e queda, então a fase tem que dar chance de se recuperar.
        self.coletaveis = pygame.sprite.Group(
            AguaCaatinga(240, 476),
            AguaCaatinga(1120, 376),
            AguaCaatinga(2425, 331),
            AguaCaatinga(3340, 386),
            AguaCaatinga(4085, 336),
            KitPrimeirosSocorros(1230, 476),
            KitPrimeirosSocorros(1790, 476),
            KitPrimeirosSocorros(2640, 476),
            KitPrimeirosSocorros(3050, 476),
            KitPrimeirosSocorros(3500, 416),    # na pedra sobre o buraco
            KitPrimeirosSocorros(3900, 476),
            KitPrimeirosSocorros(4460, 476),
            KitPrimeirosSocorros(4950, 476),
        )
        self.efeitosColeta = pygame.sprite.Group()
        self._ganhoPorGarrafa = 100 / sum(1 for item in self.coletaveis if item.tipo == "agua")

        try:
            fundoCaatinga = pygame.image.load(caminhoFundoCaatinga).convert()
            self._fundoOriginal = _criarFundoContinuo(fundoCaatinga)
        except (pygame.error, FileNotFoundError):
            self._fundoOriginal = None
        self._cactoOriginal = pygame.image.load(caminhoCacto).convert_alpha()

        self._escalaCache = None
        self._fundo = None
        self._imagensChao = []
        self._imagensFlutuantes = []
        self._imagensCacto = {}
        self._portaFechada = None
        self._portaAberta = None
        self._imagensItens = {}

    def atualizar(self, jogador):

        teclas = pygame.key.get_pressed()

        tecla_reinicia = (
            teclas[pygame.K_RETURN]
            or teclas[pygame.K_KP_ENTER]
            or teclas[pygame.K_SPACE]
        )

        reinicia_apertou = tecla_reinicia and not self._reinicia_ant
        self._reinicia_ant = tecla_reinicia

        if self.estado == "fim":
            self.tela_final.atualizar()

            if reinicia_apertou and self.tela_final.pode_reiniciar():
                self._venceu = True

            return
        
        dt = 1 / quadrosPorSegundo
        self.frames_fase += 1
        self._tempo += dt
        self.cenario.atualizar(dt)
        jogador.atualizar(self.plataformas, self.largura)

        for calango in self.calangosEmCena:
            calango.atualizar(dt, jogador.rect.centerx)

        if not self.usaEnergia:
            jogador.energia = jogador.energiaMax
            jogador.fadiga = False

        if jogador.rect.top > self.altura:
            jogador.vida = 0.0

        for cacto in self.cactos:
            if jogador.rect.colliderect(cacto):
                if jogador.sofrerDano(self.danoCacto):
                    self._empurrar(jogador, cacto)
                break

        self.coletaveis.update(dt)
        self.efeitosColeta.update(dt)

        for item in pygame.sprite.spritecollide(jogador, self.coletaveis, False):
            if not item.coletado:
                item.aplicar(jogador, self.efeitosColeta)
                if item.tipo == "agua":
                    restantes = sum(
                        1 for outro in self.coletaveis
                        if outro.tipo == "agua" and not outro.coletado
                    )
                    self.sobrevivencia.beberAgua(self._ganhoPorGarrafa,ultima=restantes == 0)

        self.sobrevivencia.atualizar(jogador, dt)
        self.camera = max( 0,min(jogador.rect.centerx - larguraTela // 2,self.comprimento - larguraTela))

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

    def _encerrar(self):
        quadro = pygame.Surface((larguraTela, alturaTela))
        self.estado = "jogando"
        self.desenhar(quadro)
        self.estado = "fim"
        audio.tocar("vitoria")
        self.tela_final.iniciar("vitoria",quadro,self.frames_fase // quadrosPorSegundo)

    def concluida(self, jogador):
        """Avança para o Pampa somente após confirmar a tela de vitória."""
        if (self.estado == "jogando"and self.sobrevivencia.hidratado
            and jogador.rect.colliderect(self.porta)):
            self._encerrar()
        return self._venceu
    
    def irParaFim(self, jogador):
        """Libera a saída da Caatinga e posiciona o jogador diante da porta."""
        self.sobrevivencia.hidratacao = 100.0
        jogador.renascer(self.porta.left - 110, 432)
        self.camera = max(0, min(jogador.rect.centerx - larguraTela // 2, self.comprimento - larguraTela))

    def _refazerCache(self, escala):
        self._escalaCache = escala
        if self._fundoOriginal:
            tamanho = (round(larguraTela * escala), round(alturaTela * escala))
            self._fundo = _escalarFundoContinuo(self._fundoOriginal, tamanho[0], tamanho[1])
        self._imagensChao = [terreno_caatinga.criar_ilha_chao(p.w, escala, semente=p.x + 11) for p in self._chao]
        self._imagensFlutuantes = [terreno_caatinga.criar_plataforma(p.w, p.h, escala, semente=p.x + p.y) for p in self._flutuantes]
        self._imagensCacto = {}
        for tipo, (w, h, _) in self.tiposCacto.items():
            self._imagensCacto[tipo] = pygame.transform.smoothscale(
                self._cactoOriginal, (round(w * escala), round(h * escala)))
        self._portaFechada = _criarPorta(self.porta.w, self.porta.h, escala, aberta=False)
        self._portaAberta = _criarPorta(self.porta.w, self.porta.h, escala, aberta=True)
        self._imagensItens = {}

    def _imagemItem(self, item, escala):
        chave = type(item)
        if chave not in self._imagensItens:
            largura, altura = item.imagem.get_size()
            self._imagensItens[chave] = pygame.transform.scale(
                item.imagem, (round(largura * escala), round(altura * escala))
            )
        return self._imagensItens[chave]

    def desenhar(self, superficie, escala=1.0, deslocamento=(0, 0)):
        if self.estado == "fim":
            quadro = pygame.Surface((larguraTela, alturaTela))
            self.tela_final.desenhar(quadro)

            tamanho = (round(larguraTela * escala), round(alturaTela * escala))
            quadro = pygame.transform.scale(quadro, tamanho)

            superficie.blit(quadro, deslocamento)
            return
        
        if escala != self._escalaCache:
            self._refazerCache(escala)
        deslocamentoX, deslocamentoY = deslocamento
        camera = self.camera

        if self._fundo:
            larguraFundo = self._fundo.get_width()
            posicao = -round(camera * escala / 3) % larguraFundo
            superficie.blit(self._fundo, (deslocamentoX + posicao - larguraFundo, deslocamentoY))
            superficie.blit(self._fundo, (deslocamentoX + posicao, deslocamentoY))
        else:
            superficie.fill((240, 190, 120))
        self.cenario.desenharFundo(superficie, escala, deslocamento, camera)

        for plataforma, (imagem, folga) in zip(self._chao, self._imagensChao):
            x = plataforma.x - camera
            if x + plataforma.w > 0 and x < larguraTela:
                posChao = ( deslocamentoX + round(x * escala),deslocamentoY + round((plataforma.y - folga) *escala),)
                superficie.blit(imagem, posChao)

        for plataforma, (imagem, folga) in zip(self._flutuantes, self._imagensFlutuantes):
            x = plataforma.x - camera
            if x + plataforma.w > 0 and x < larguraTela:
                posFlut = (
                    deslocamentoX + round(x * escala),
                    deslocamentoY + round((plataforma.y - folga) * escala),
                )
                superficie.blit(imagem, posFlut)

        for calango in self.calangosEmCena:
            calango.desenhar(superficie, escala, deslocamento, camera, larguraTela)

        x = self.porta.x - camera
        if -100 < x < larguraTela:
            imagem = self._portaAberta if self.sobrevivencia.hidratado else self._portaFechada
            posPorta = (
                deslocamentoX + round(x * escala),
                deslocamentoY + round(self.porta.y * escala),
            )
            superficie.blit(imagem, posPorta)

        for xCentro, tipo, yBase in self._cactoInfo:
            w, h, _ = self.tiposCacto[tipo]
            x = xCentro - w / 2 - camera
            if -90 < x < larguraTela:
                # o PNG tem uma folguinha embaixo: a base visível fica ~2px abaixo do chão
                posCacto = (deslocamentoX + round(x * escala),deslocamentoY + round((yBase + 2 - 0.94 * h) *escala),)
                superficie.blit(self._imagensCacto[tipo], posCacto)

        for item in self.coletaveis:
            xItem = item.rect.x - camera
            if xItem + item.rect.w < -40 or xItem > larguraTela + 40:
                continue
            if item.coletado:
                w, h = item.imagem.get_size()
                tam = (max(1, round(w * escala)), max(1, round(h * escala)))
                imagem = pygame.transform.scale(item.imagem, tam)
                flutuacao = 0.0
            else:
                imagem = self._imagemItem(item, escala)
                flutuacao = math.sin(self._tempo * 3.5 + item.rect.x * 0.05) * 3.0
            posItem = (
                deslocamentoX + round(xItem * escala),
                deslocamentoY + round((item.rect.y + flutuacao) * escala),
            )
            superficie.blit(imagem, posItem)

        for efeito in self.efeitosColeta:
            xEf = efeito.rect.x - camera
            if -60 <= xEf <= larguraTela + 60:
                w, h = efeito.imagem.get_size()
                tamEf = (max(1, round(w * escala)), max(1, round(h * escala)))
                imgEf = pygame.transform.scale(efeito.imagem, tamEf)
                posEf = (
                    deslocamentoX + round(xEf * escala),
                    deslocamentoY + round(efeito.rect.y * escala),
                )
                superficie.blit(imgEf, posEf)

        self.cenario.desenharPoeira(superficie, escala, deslocamento, camera)


def _criarPorta(largura, altura, escala, aberta):
    """Porta em arco de pixel art, com contorno escuro e pixels maiores."""
    larguraBase = max(1, round(largura * escala / 2))
    alturaBase = max(1, round(altura * escala / 2))

    superficie = pygame.Surface((larguraBase, alturaBase), pygame.SRCALPHA)
    w, h = superficie.get_size()

    contorno = (30, 20, 18)
    barro = (166, 91, 55)
    madeira = (112, 70, 43)
    madeiraClara = (145, 96, 57)
    dourado = (255, 190, 65)

    pygame.draw.rect(superficie, contorno, (1, 5, w - 2, h - 5))
    pygame.draw.ellipse(superficie, contorno, (1, 0, w - 2, w))

    pygame.draw.rect(superficie, barro, (3, 7, w - 6, h - 7))
    pygame.draw.ellipse(superficie, barro, (3, 2, w - 6, w - 2))

    pygame.draw.rect(superficie, contorno, (5, 10, w - 10, h - 10))
    pygame.draw.ellipse(superficie, contorno, (5, 5, w - 10, w - 5))

    if aberta:
        pygame.draw.rect(superficie, (255, 177, 65), (7, 12, w - 14, h - 12))
        pygame.draw.ellipse(superficie, (255, 205, 100), (7, 7, w - 14, w - 7))

        for x in range(9, w - 8, 4):
            pygame.draw.line(superficie, (255, 235, 160), (x, 10), (x, h - 3), 1)

        pygame.draw.rect(superficie, madeira, (7, h // 2, 4, h // 2 - 2))
    else:
        pygame.draw.rect(superficie, madeira, (7, 12, w - 14, h - 12))
        pygame.draw.ellipse(superficie, madeira, (7, 7, w - 14, w - 7))

        for x in range(10, w - 8, 5):
            pygame.draw.line(superficie, madeiraClara, (x, 12), (x, h - 3), 1)

        for y in (h // 2, h - 9):
            pygame.draw.rect(superficie, (65, 65, 75), (6, y, w - 12, 2))

        pygame.draw.rect(superficie, contorno, (w // 2 - 3, h // 2 - 5, 7, 9))
        pygame.draw.rect(superficie, dourado, (w // 2 - 2, h // 2 - 4, 5, 7))

    pygame.draw.rect(superficie, (255, 195, 65), (w // 2 - 2, 2, 5, 5))

    tamanhoFinal = (max(1, round(largura * escala)), max(1, round(altura * escala)))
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
    pygame.draw.rect(
        superficie,
        (122, 74, 42),
        corpo.inflate(-round(4 * k), -round(4 * k)),
        border_radius=round(7 * k),
    )
    sombra = corpo.inflate(-round(4 * k), -round(4 * k))
    sombra.top = sombra.bottom - round(7 * k)
    sombra.height = round(5 * k)
    pygame.draw.rect(superficie, (94, 55, 32), sombra, border_radius=round(4 * k))
    for indice in range(round(largura / 26)):
        x = round((10 + indice * 26 + (indice % 2) * 7) * k)
        pygame.draw.ellipse(
            superficie, (94, 55, 32), (x, topo + round(11 * k), round(10 * k), round(4 * k))
        )

    alturaGrama = round(9 * k)
    pygame.draw.rect(
        superficie,
        contorno,
        (0, 0, larguraPx, alturaGrama + round(2 * k)),
        border_radius=round(5 * k),
    )
    pygame.draw.rect(
        superficie,
        (176, 170, 72),
        (round(2 * k), round(2 * k), larguraPx - round(4 * k), alturaGrama - round(2 * k)),
        border_radius=round(4 * k),
    )

    passo = round(14 * k)
    for indice, x in enumerate(range(round(6 * k), larguraPx - round(10 * k), passo)):
        queda = round((5 if indice % 2 else 8) * k)
        pontos = [
            (x, alturaGrama - round(1 * k)),
            (x + passo, alturaGrama - round(1 * k)),
            (x + passo // 2, alturaGrama + queda),
        ]
        pygame.draw.polygon(superficie, (150, 140, 58), pontos)
    pygame.draw.rect(
        superficie,
        (206, 200, 114),
        (round(4 * k), round(3 * k), larguraPx - round(8 * k), round(2 * k)),
    )
    return superficie


pastaRecursos = os.path.join(os.path.dirname(os.path.dirname(__file__)), "recursos")
caminhoFundoPampa = os.path.join(pastaRecursos, "fundos", "fundo_pampa.png")




class FasePampa:
    """Física de enchente e plataformas para o jogador compartilhado."""

    LARGURA = 800          # tamanho interno da cena (como era a janela do Pampa)
    ALTURA = 450
    LARGURA_FASE = 3000
    FPS = 60

    GRAVIDADE = 0.5
    ESCALA_VISUAL = larguraTela / LARGURA

    def __init__(self, jogador):
        self.jogador = jogador
        self.largura = self.LARGURA_FASE
        self.altura = alturaTela
        self.pontoInicial = (100, 300)
        self.camera = 0

        # os módulos do Pampa carregam arquivos por caminho relativo à pasta deles
        pastaAnterior = os.getcwd()
        os.chdir(pastaPampa)
        try:
            self._montar()
        finally:
            os.chdir(pastaAnterior)

    def _montar(self):

        self._tela = pygame.Surface((self.LARGURA, self.ALTURA))

        # Plano de fundo
        fundo = pygame.image.load(caminhoFundoPampa).convert()
        proporcao = self.ALTURA / fundo.get_height()
        self._fundo = pygame.transform.scale(
            fundo, (int(fundo.get_width() * proporcao), self.ALTURA)
        )
        self._larguraFundo = self._fundo.get_width()

        # Plataformas e sistemas do jogo
        self.plataformas = plataformas_pampa.criar_fase()
        self.lago = agua_pampa.Agua()
        self.chuva = agua_pampa.Chuva(self.LARGURA, self.ALTURA)
        self.status = agua_pampa.Status()
        self.perigos = perigos_pampa.Perigos(self.plataformas, self.LARGURA, self.LARGURA_FASE)
        self.clima = efeitos_pampa.Clima(self.LARGURA, self.ALTURA)

        self.chao_fim = next(
            (p.rect.top for p in reversed(self.plataformas)
             if p.tipo == "normal" and p.rect.right >= self.LARGURA_FASE - 200),
            400,
        )
        self.meta = telas.Meta(self.LARGURA_FASE, self.chao_fim)
        self.tela_final = telas.TelaFinal(self.LARGURA, self.ALTURA)

        self.tecla_pulo = None
        self.estava_na_agua = False
        self.resto_x = 0.0
        self.resto_y = 0.0
        self.tempo_nado = 99
        self.estado = "jogando"
        self.frames_fase = 0
        self._venceu = False

        # teclas "já apertadas" (para detectar só o momento do aperto)
        self._r_ant = True
        self._reinicia_ant = True


    @property
    def oxigenio(self):
        return self.status.oxigenio


    def _plataforma_pisada(self):
        """Devolve a plataforma em que o jogador está em pé (ou None)."""
        for p in self.plataformas:
            if (p.solida()
                    and self.jogador.rect.bottom == p.rect.top
                    and self.jogador.rect.right > p.rect.left
                    and self.jogador.rect.left < p.rect.right):
                return p
        return None

    def _calcularCamera(self):
        camera_x = self.jogador.rect.centerx - self.LARGURA // 2
        return max(0, min(camera_x, self.LARGURA_FASE - self.LARGURA))

    def _desenharCena(self, camera_x):
        tela = self._tela
        # Fundo com paralaxe
        deslocamento = -(camera_x * 0.3) % self._larguraFundo
        tela.blit(self._fundo, (deslocamento - self._larguraFundo, 0))
        tela.blit(self._fundo, (deslocamento, 0))

        self.lago.desenhar_fundo(tela, camera_x)
        self.perigos.desenhar_fundo(tela, camera_x)

        for p in self.plataformas:
            p.desenhar(tela, camera_x)

        self.meta.desenhar(tela, camera_x, self.frames_fase)
        self.perigos.desenhar_frente(tela, camera_x)
        if not self.perigos.piscando():
            self.jogador.desenhar(
                tela, cameraX=camera_x, escalaVisual=1 / self.ESCALA_VISUAL,
            )

        self.lago.desenhar_frente(tela, camera_x)
        self.clima.desenhar_chuva(tela)
        self.clima.desenhar_escuridao(tela, (self.jogador.rect.centerx - camera_x, self.jogador.rect.centery))

    def _encerrar(self):
        self._desenharCena(self.camera)
        self.estado = "fim"
        audio.tocar("vitoria")
        self.tela_final.iniciar("vitoria", self._tela, self.frames_fase // self.FPS)

    def registrarPulo(self, tecla):
        self.tecla_pulo = tecla

    def atualizar(self, jogador):
        teclas = pygame.key.get_pressed()

        pulo_segurando = teclas[pygame.K_SPACE] or teclas[pygame.K_UP] or teclas[pygame.K_w]
        tecla_pulo = self.tecla_pulo
        self.tecla_pulo = None
        r_apertou = teclas[pygame.K_r] and not self._r_ant
        tecla_reinicia = teclas[pygame.K_RETURN] or teclas[pygame.K_KP_ENTER] or teclas[pygame.K_SPACE]
        reinicia_apertou = tecla_reinicia and not self._reinicia_ant
        self._r_ant = teclas[pygame.K_r]
        self._reinicia_ant = tecla_reinicia

        if self.estado == "fim":
            self.tela_final.atualizar()
            if reinicia_apertou and self.tela_final.pode_reiniciar():
                self._venceu = True
            return

        if r_apertou:                            # troca a fase da chuva
            self.chuva.proxima_fase()

        self.frames_fase += 1

        # Chuva, nível da água e efeitos visuais de tempestade
        self.chuva.atualizar(self.lago.nivel)
        self.lago.atualizar(self.chuva.intensidade)
        self.clima.atualizar(self.chuva.intensidade, self.lago.nivel)
        if self.clima.trovao():
            audio.tocar("trovao")
        audio.musica_volume(audio.VOLUME_MUSICA * (1.0 - 0.55 * self.clima.tempestade))

        estava_no_chao = jogador.noChao
        jogador.noChao = self._plataforma_pisada() is not None
        jogador._plataformas = [p.rect for p in self.plataformas if p.solida()]
        jogador.lerTeclas(teclas)
        corpo = jogador.rect
        nadando = agua_pampa.na_agua(corpo, self.lago.nivel)
        if nadando and not self.estava_na_agua:
            audio.tocar("splash")
        self.estava_na_agua = nadando

        # Movimento horizontal (na água: mais lento e arrastado pela correnteza)
        dx = jogador.velocidadeX
        deslocamento_x = dx
        if nadando:
            deslocamento_x *= agua_pampa.AGUA_FATOR_VEL
            deslocamento_x += perigos_pampa.forca_correnteza(self.chuva.intensidade)
        deslocamento_x += self.resto_x
        passo_x = int(deslocamento_x)
        self.resto_x = deslocamento_x - passo_x

        corpo.x += passo_x
        # Colisão horizontal
        for p in self.plataformas:
            if p.solida() and corpo.colliderect(p.rect):
                if passo_x > 0:
                    corpo.right = p.rect.left
                elif passo_x < 0:
                    corpo.left = p.rect.right

        # Anda apenas dentro do limite da fase
        if corpo.left < 0:
            corpo.left = 0
        if corpo.right > self.LARGURA_FASE:
            corpo.right = self.LARGURA_FASE

        # Pulo (na água o botão vira nado: várias braçadas seguidas)
        if nadando:
            self.tempo_nado += 1
            if ((tecla_pulo is not None and self.tempo_nado >= agua_pampa.NADO_MIN_APERTO)
                    or (pulo_segurando and self.tempo_nado >= agua_pampa.NADO_MIN_SEGURAR)):
                jogador.velocidadeY = min(jogador.velocidadeY, agua_pampa.impulso_de_nado(corpo, self.lago.nivel, jogador.noChao))
                self.tempo_nado = 0
                audio.tocar("nado")
        elif tecla_pulo is not None:
            jogador.pular(tecla_pulo)
            corpo = jogador.rect

        # Gravidade
        if nadando:
            jogador.velocidadeY = (jogador.velocidadeY + agua_pampa.AGUA_GRAVIDADE) * agua_pampa.AGUA_ATRITO
            if jogador.velocidadeY > agua_pampa.AGUA_QUEDA_MAX:
                jogador.velocidadeY = max(agua_pampa.AGUA_QUEDA_MAX, jogador.velocidadeY * agua_pampa.AGUA_ATRITO_ENTRADA)
            passo = jogador.velocidadeY + self.resto_y          # o Rect só guarda pixels inteiros
            mover = int(passo)
            self.resto_y = passo - mover
            corpo.y += mover
        else:
            self.resto_y = 0.0
            jogador.velocidadeY += self.GRAVIDADE
            corpo.y += jogador.velocidadeY

        velocidade_queda = jogador.velocidadeY

        # Colisão vertical: pousa ou bate a cabeça em algo no topo
        for p in self.plataformas:
            if p.solida() and corpo.colliderect(p.rect):
                if jogador.velocidadeY > 0:          # caindo
                    corpo.bottom = p.rect.top
                    jogador.velocidadeY = 0
                    self.resto_y = 0.0
                elif jogador.velocidadeY < 0:        # subindo
                    corpo.top = p.rect.bottom
                    jogador.velocidadeY = 0
                    self.resto_y = 0.0

        # Em qual plataforma o jogador está pisando?
        pisada = self._plataforma_pisada()
        jogador.noChao = pisada is not None
        if jogador.noChao:
            jogador.velocidadeY = 0
            jogador.pulosRestantes = 2

        # Atualiza plataformas (afundar, sumir, voltar)
        for p in self.plataformas:
            desceu = p.atualizar(p is pisada, dx == 0, corpo)
            if p is pisada:
                corpo.y += desceu    # o jogador desce junto com a plataforma

        jogador.posicao.update(corpo.topleft)
        jogador._fatorVirada = float(jogador.direcao)

        if nadando and not jogador.noChao:
            if self.tempo_nado < 12:
                jogador.animador.tocar("pulando")
            else:
                jogador.animador.tocar("andando" if dx else "parado")
        else:
            jogador._atualizarAnimacao(estava_no_chao, velocidade_queda)
        corpo = jogador.rect
        jogador.animador.atualizar(1000 / self.FPS)
        jogador._atualizarStatus(1.0 / self.FPS)

        self.status.vida = jogador.vida
        if self.perigos.atualizar(corpo, self.status, self.lago, self.chuva):
            audio.tocar("dano")
        self.status.atualizar(agua_pampa.cabeca_submersa(corpo, self.lago.nivel))
        jogador.vida = self.status.vida
        self.camera = self._calcularCamera()

        if corpo.top > self.ALTURA + 200:
            jogador.vida = 0.0
        elif self.meta.tocou(corpo):
            self._encerrar()

    def concluida(self, jogador):
        """passa de fase: tocou na meta e apertou ENTER/ESPAÇO na tela de vitória"""
        return self._venceu

    def irParaFim(self, jogador):
        """Posiciona o jogador perto da bandeira de chegada (atalho de teste)."""
        jogador.rect.left = self.LARGURA_FASE - 220
        jogador.rect.bottom = self.chao_fim
        jogador.posicao.update(jogador.rect.topleft)
        jogador.velocidadeY = 0
        self.camera = self._calcularCamera()

    def desenhar(self, superficie, escala=1.0, deslocamento=(0, 0)):
        if self.estado == "fim":
            self.tela_final.desenhar(self._tela)
        else:
            self._desenharCena(self._calcularCamera())

        tamanho = (round(larguraTela * escala), round(alturaTela * escala))
        if tamanho == self._tela.get_size():
            quadro = self._tela
        else:
            quadro = pygame.transform.scale(self._tela, tamanho)
        superficie.blit(quadro, deslocamento)