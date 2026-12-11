import pygame

from codigo.telas import interface as telas
from codigo.configuracoes import alturaTela, larguraTela

ICONE_ENERGIA = (
    "....oooo.",
    "...oyyyo.",
    "..oyyyo..",
    ".oyyyyyo.",
    ".ooooyyo.",
    "...oyyo..",
    "..oyyo...",
    ".oyyo....",
    ".ooo.....",
)
PAL_ENERGIA = {"o": (70, 42, 8), "y": (255, 218, 64)}

ICONE_FOGO = (
    "....oo...",
    "...orro..",
    "..orro...",
    ".orooro..",
    ".oroyoro.",
    "oroyyyoro",
    "oroyyyoro",
    ".oroooor.",
    "..ooooo..",
)
PAL_FOGO = {"o": (72, 22, 12), "r": (232, 74, 28), "y": (255, 216, 74)}


class Painel:
    """HUD estilizado com coletáveis e barras pixel art (padrão Pampa) de
    Vida e Energia em todas as fases, além de Hidratação (Caatinga) e O2 (Pampa)."""

    # botão da tela de morte (coordenadas do jogo 960x540)
    botaoMorte = pygame.Rect(330, 320, 300, 64)

    def __init__(self, inventario, tiposColetaveis):
        self.inventario = inventario
        self.tiposColetaveis = tiposColetaveis
        self._escala = None
        self.fonte = None
        self.fonteContagem = None
        self.fonteTitulo = None
        self.fonteBarra = None
        self.fonteMorte = None
        self.fonteBotao = None
        self._iconesOriginais = {tipo: tipo(0, 0).imagem for tipo in tiposColetaveis}
        self._iconesEscalados = {}
        self._painelFundo = None
        self._hudStatus = pygame.Surface((380, 108), pygame.SRCALPHA)
        self._telaMorte = pygame.Surface((800, 450), pygame.SRCALPHA)
        self._linhasMorte = pygame.Surface((800, 450), pygame.SRCALPHA)
        for y in range(0, 450, 4):
            self._linhasMorte.fill((0, 0, 0, 46), (0, y, 800, 2))
        self._frameMorte = 0
        self._frameVitoria = 0
        self._confetes = []

    # botões da tela de vitória (coordenadas do jogo 960x540)
    botaoJogarNovamente = pygame.Rect(220, 316, 240, 52)
    botaoVoltarMenu = pygame.Rect(500, 316, 240, 52)

    def _criarMoldura(self, larguraPx, alturaPx, escala):
        painel = pygame.Surface((larguraPx, alturaPx), pygame.SRCALPHA)
        b = max(2, round(3 * escala))
        painel.fill((24, 15, 10, 240))
        pygame.draw.rect(painel, (112, 68, 36, 240), (b, b, larguraPx - 2 * b, alturaPx - 2 * b))
        pygame.draw.rect(painel, (156, 102, 56, 240), (b, b, larguraPx - 2 * b, max(1, round(2 * escala))))
        pygame.draw.rect(painel, (22, 18, 16, 205), (b * 2, b * 2, larguraPx - 4 * b, alturaPx - 4 * b))

        tamCanto = max(3, round(6 * escala))
        for cx in (b, larguraPx - b - tamCanto):
            pygame.draw.rect(painel, (47, 168, 79, 255), (cx, b, tamCanto, tamCanto))
            pygame.draw.rect(painel, (140, 224, 99, 255), (cx, b, max(2, tamCanto // 2), max(2, tamCanto // 2)))
        return painel

    def _criarRecursos(self, escala):
        if escala == self._escala:
            return
        self._escala = escala
        self.fonte = pygame.font.Font(None, max(12, round(22 * escala)))
        self.fonteContagem = pygame.font.Font(None, max(14, round(24 * escala)))
        self.fonteTitulo = pygame.font.Font(None, max(14, round(23 * escala)))
        self.fonteBarra = pygame.font.Font(None, max(12, round(18 * escala)))
        self.fonteMorte = pygame.font.Font(None, max(20, round(56 * escala)))
        self.fonteBotao = pygame.font.Font(None, max(14, round(34 * escala)))

        tamanhoIcone = max(8, round(22 * escala))
        self._iconesEscalados = {
            tipo: pygame.transform.scale(img, (tamanhoIcone, tamanhoIcone))
            for tipo, img in self._iconesOriginais.items()
        }

        largura = round(176 * escala)
        altura = round((44 + 32 * len(self.tiposColetaveis)) * escala)
        painel = self._criarMoldura(largura, altura, escala)

        yDiv = round(34 * escala)
        pygame.draw.line(painel, (86, 140, 68, 200), (round(12 * escala), yDiv),
                         (largura - round(12 * escala), yDiv), max(1, round(2 * escala)))

        self._painelFundo = painel

    def desenhar(self, superficie, escala=1.0, deslocamento=(0, 0), jogador=None,
                 sobrevivencia=None, oxigenio=None, fogosApagados=None, metaFogos=15):
        """Desenha no tamanho real da tela para manter texto, barras e ícones nítidos."""
        self._criarRecursos(escala)
        deslocamentoX, deslocamentoY = deslocamento

        def ponto(x, y):
            return (deslocamentoX + round(x * escala), deslocamentoY + round(y * escala))

        superficie.blit(self._painelFundo, ponto(10, 10))

        sombraTitulo = self.fonteTitulo.render("COLETÁVEIS", True, (18, 12, 8))
        titulo = self.fonteTitulo.render("COLETÁVEIS", True, (255, 220, 120))
        superficie.blit(sombraTitulo, ponto(25, 21))
        superficie.blit(titulo, ponto(24, 20))

        alturaLinha = 32
        for indice, tipo in enumerate(self.tiposColetaveis):
            y = 50 + indice * alturaLinha
            pygame.draw.circle(superficie, tipo.cor, ponto(30, y + 8), round(8 * escala))
            texto = f"{tipo.rotulo}: {self.inventario.contar(tipo.tipo)}"
            superficie.blit(self.fonte.render(texto, True, (255, 255, 255)), ponto(46, y))

        if jogador is not None:
            self._desenharStatus(superficie, escala, ponto, jogador, sobrevivencia, oxigenio,
                                 fogosApagados, metaFogos)

    def _desenharLinhaBarra(self, hud, y, fracao, icone, paleta, cores, rotulo, corRotulo, ms, alerta=False, piscarHit=False):
        telas._caixa_icone(hud, 2, y, icone, paleta, alerta, ms)
        telas._barra(hud, 36, y + 4, fracao, cores[0], cores[1], cores[2], alerta, ms)
        telas.texto(hud, rotulo, 214, y + 6, 2, corRotulo)
        if piscarHit:
            hud.fill((255, 255, 255), (36, y + 4, 168, 2))
        if alerta and (ms // 140) % 2 == 0:
            telas.texto(hud, "!", 306, y + 6, 2, (255, 90, 80))

    def _desenharStatus(self, superficie, escala, ponto, jogador, sobrevivencia, oxigenio,
                        fogosApagados=None, metaFogos=15):
        ms = pygame.time.get_ticks()
        hud = self._hudStatus
        hud.fill((0, 0, 0, 0))

        vida = jogador.vida / max(1.0, jogador.vidaMax)
        energia = jogador.energia / max(1.0, jogador.energiaMax)
        baixaVida = vida < telas.BAIXO
        baixaEnergia = energia < telas.BAIXO or jogador.fadiga
        piscarHit = jogador.invulneravelTempo > 0 and int(jogador.invulneravelTempo * 14) % 2 == 0

        self._desenharLinhaBarra(
            hud, 2, vida, telas.ICONE_CORACAO, telas.PAL_CORACAO,
            ((214, 52, 62), (250, 134, 138), (150, 24, 40)),
            "VIDA", (255, 205, 205), ms, alerta=baixaVida, piscarHit=piscarHit,
        )
        self._desenharLinhaBarra(
            hud, 34, energia, ICONE_ENERGIA, PAL_ENERGIA,
            ((234, 184, 42), (255, 232, 128), (170, 114, 18)),
            "ENERGIA", (255, 238, 175), ms, alerta=baixaEnergia,
        )

        if sobrevivencia is not None:
            hidr = sobrevivencia.hidratacao / 100.0
            rotuloHidr = "SAIDA!" if sobrevivencia.hidratado else "HIDR."
            corHidr = (255, 230, 90) if sobrevivencia.hidratado else (190, 225, 255)
            self._desenharLinhaBarra(
                hud, 66, hidr, telas.ICONE_BOLHA, telas.PAL_BOLHA,
                ((60, 150, 255), (160, 215, 255), (30, 95, 180)),
                rotuloHidr, corHidr, ms, alerta=not sobrevivencia.hidratado and vida < telas.BAIXO,
            )
        elif oxigenio is not None:
            o2 = oxigenio / 100.0
            self._desenharLinhaBarra(
                hud, 66, o2, telas.ICONE_BOLHA, telas.PAL_BOLHA,
                ((60, 190, 240), (170, 230, 255), (30, 120, 180)),
                "O2", (200, 235, 255), ms, alerta=o2 < telas.BAIXO,
            )
        elif fogosApagados is not None:
            meta = max(1, metaFogos)
            progressoFogos = min(1.0, fogosApagados / meta)
            completo = fogosApagados >= meta
            rotuloFogos = "BOSS!" if completo else f"FOGOS {fogosApagados}/{meta}"
            corRotulo = (255, 230, 90) if completo else (255, 215, 170)
            coresFogos = (
                ((70, 195, 95), (160, 240, 145), (35, 125, 55))
                if completo else
                ((235, 108, 36), (255, 188, 92), (162, 54, 16))
            )
            self._desenharLinhaBarra(
                hud, 66, progressoFogos, ICONE_FOGO, PAL_FOGO,
                coresFogos, rotuloFogos, corRotulo, ms,
            )

        largPx = round(hud.get_width() * escala)
        altPx = round(hud.get_height() * escala)
        hudEscalado = pygame.transform.scale(hud, (largPx, altPx))
        superficie.blit(hudEscalado, ponto(196, 8))

    # tela de morte (mesmo design pixel art do Pampa)
    botaoMorte = pygame.Rect(240, 310, 480, 60)

    def reiniciarMorte(self):
        self._frameMorte = 0
        self._frameVitoria = 0
        self._confetes = []

    # botões da tela de vitória (coordenadas do jogo 960x540)
    botaoJogarNovamente = pygame.Rect(220, 316, 240, 52)
    botaoVoltarMenu = pygame.Rect(500, 316, 240, 52)

    def retanguloBotaoMorte(self, escala, deslocamento):
        """o botão 'tentar novamente' em coordenadas reais da tela (pro clique do mouse)"""
        r = self.botaoMorte
        return pygame.Rect(deslocamento[0] + round(r.x * escala), deslocamento[1] + round(r.y * escala),
                           round(r.w * escala), round(r.h * escala))

    def desenharMorte(self, superficie, escala=1.0, deslocamento=(0, 0)):
        import math

        self._frameMorte += 1
        t = self._frameMorte
        telaMorte = self._telaMorte
        telaMorte.fill((70, 0, 8, 150))
        telaMorte.blit(self._linhasMorte, (0, 0))

        larg, alt = 800, 450
        cx = larg // 2
        px, py = cx - 300, alt // 2 - 118
        w, h = 600, 236

        # Moldura estilo Pampa
        telaMorte.fill((16, 14, 24), (px - 4, py - 4, w + 8, h + 8))
        telaMorte.fill((214, 52, 62), (px - 2, py - 2, w + 4, h + 4))
        telaMorte.fill((8, 8, 24, 224), (px, py, w, h))

        balanco = round(math.sin(t * 0.08) * 2) * 2
        tremor = (t % 4 - 2) * 2 if t < 20 else 0
        telas.texto(telaMorte, "GAME OVER", cx + tremor, py + 28 + balanco, 8,
                    (236, 64, 64), (110, 10, 20), (40, 0, 8), "centro")
        telas.texto(telaMorte, "VOCÊ NÃO SOBREVIVEU", cx, py + 128, 3, (255, 255, 255), alinhar="centro")
        telas.texto(telaMorte, "TENTE DE NOVO", cx, py + 164, 3, (255, 190, 120), alinhar="centro")

        if (t // 30) % 2 == 0:
            telas.texto(telaMorte, "PRESSIONE ENTER OU CLIQUE AQUI", cx, py + 204, 2,
                        (255, 255, 255), alinhar="centro")

        tamanhoFinal = (round(larguraTela * escala), round(alturaTela * escala))
        superficie.blit(pygame.transform.scale(telaMorte, tamanhoFinal), deslocamento)

    def reiniciarVitoria(self):
        self._frameVitoria = 0
        self._confetes = []

    def retangulosBotoesVitoria(self, escala, deslocamento):
        def converter(r):
            return pygame.Rect(deslocamento[0] + round(r.x * escala), deslocamento[1] + round(r.y * escala),
                               round(r.w * escala), round(r.h * escala))
        return converter(self.botaoJogarNovamente), converter(self.botaoVoltarMenu)

    def desenharVitoria(self, superficie, escala=1.0, deslocamento=(0, 0)):
        import math
        import random

        self._frameVitoria += 1
        t = self._frameVitoria
        telaVit = self._telaMorte
        telaVit.fill((0, 26, 18, 150))
        telaVit.blit(self._linhasMorte, (0, 0))

        # Confetes pixel art festivos
        if len(self._confetes) < 120:
            for _ in range(2):
                self._confetes.append([
                    random.uniform(0, 800), -6.0,
                    random.uniform(-0.6, 0.6), random.uniform(1.6, 3.4),
                    random.choice(telas.CONFETES), random.random() * 6.0,
                ])
        vivos = []
        for c in self._confetes:
            c[1] += c[3]
            c[0] += c[2] + math.sin(t * 0.08 + c[5]) * 0.8
            if c[1] < 458:
                vivos.append(c)
                telaVit.fill((16, 14, 24), (int(c[0]) - 1, int(c[1]) - 1, 7, 7))
                telaVit.fill(c[4], (int(c[0]), int(c[1]), 5, 5))
        self._confetes = vivos

        cx = 400
        w, h = 660, 250
        px, py = cx - w // 2, 225 - h // 2

        telaVit.fill((16, 14, 24), (px - 4, py - 4, w + 8, h + 8))
        telaVit.fill((255, 214, 64), (px - 2, py - 2, w + 4, h + 4))
        telaVit.fill((8, 8, 24, 224), (px, py, w, h))

        balanco = round(math.sin(t * 0.08) * 2) * 2
        corTitulo = telas.CORES_VITORIA[(t // 10) % len(telas.CORES_VITORIA)]
        telas.texto(telaVit, "PARABÉNS!", cx, py + 24 + balanco, 5,
                    corTitulo, (120, 60, 0), (40, 20, 0), "centro")
        telas.texto(telaVit, "VOCÊ DERROTOU O TUPÃ-AÇU!", cx, py + 94, 3,
                    (255, 255, 255), alinhar="centro")

        # Botões em coordenadas 800x450 alinhados com botaoJogarNovamente / botaoVoltarMenu
        rectJogar, rectMenu = self.retangulosBotoesVitoria(escala, deslocamento)
        mouseReal = pygame.mouse.get_pos()
        for rectReal, rx, label, corBase, corClara in (
            (rectJogar, 183, "JOGAR NOVAMENTE", (52, 132, 54), (92, 190, 80)),
            (rectMenu, 417, "VOLTAR AO MENU", (142, 88, 36), (195, 132, 60)),
        ):
            ry, rw, rh = 263, 200, 43
            hover = rectReal.collidepoint(mouseReal)
            corBorda = (255, 220, 70) if hover else (190, 210, 160)
            corFundo = corClara if hover else corBase
            telaVit.fill((16, 14, 24), (rx - 2, ry - 2, rw + 4, rh + 4))
            telaVit.fill(corBorda, (rx - 1, ry - 1, rw + 2, rh + 2))
            telaVit.fill(corFundo, (rx, ry, rw, rh))
            telas.texto(telaVit, label, rx + rw // 2, ry + 14, 2, (255, 255, 255), alinhar="centro")

        tamanhoFinal = (round(larguraTela * escala), round(alturaTela * escala))
        superficie.blit(pygame.transform.scale(telaVit, tamanhoFinal), deslocamento)
