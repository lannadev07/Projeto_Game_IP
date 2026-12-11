import math
import os
import random

import pygame

from codigo.telas import interface as telas
from codigo.configuracoes import alturaTela, controles, larguraTela

pastaRecursos = os.path.join(os.path.dirname(__file__), "..", "..", "recursos")
caminhoFundoTitulo = os.path.join(pastaRecursos, "fundos", "fundo_titulo.png")

branco = (255, 255, 255)
amarelo = (255, 220, 70)


def _carregarFundo():
    try:
        return pygame.image.load(caminhoFundoTitulo).convert()
    except (pygame.error, FileNotFoundError):
        return None


class TelaInicial:
    """tela de título (botão INICIAR ou ENTER) com animações de ambiente e botão."""

    def __init__(self):
        self.botaoBase = pygame.Rect(0, 0, 220, 54)
        self.botaoBase.center = (larguraTela // 2 - 126, 452)
        self.botao = pygame.Rect(self.botaoBase)
        self.botaoTutorialBase = pygame.Rect(0, 0, 220, 54)
        self.botaoTutorialBase.center = (larguraTela // 2 + 126, 452)
        self.botaoTutorial = pygame.Rect(self.botaoTutorialBase)

        self.tutorialAberto = False
        self._abaTutorial = 0  # 0 = Comandos, 1 = Fases e Objetivos
        self._abaComandosRect = pygame.Rect(70, 74, 210, 32)
        self._abaFasesRect = pygame.Rect(292, 74, 270, 32)
        self._botaoVoltarRect = pygame.Rect(larguraTela // 2 - 95, 458, 190, 40)
        self._fundoOriginal = _carregarFundo()
        self._escalaCache = None
        self._fundo = None
        self._fonteTitulo = None
        self._fonteBotao = None
        self._fontePequena = None
        self._hudMenu = pygame.Surface((larguraTela, alturaTela), pygame.SRCALPHA)

        rng = random.Random(42)
        # Folhas e partículas de luz flutuando pelo menu
        self._particulas = [
            {
                "x": rng.uniform(0, larguraTela),
                "y": rng.uniform(0, alturaTela),
                "vx": rng.uniform(18, 42),
                "vy": rng.uniform(-12, 16),
                "tam": rng.uniform(3.0, 6.0),
                "fase": rng.uniform(0, math.tau),
                "tipo": "folha" if i % 2 == 0 else "brilho",
            }
            for i in range(28)
        ]
        # Pássaros distantes cruzando o céu
        self._passaros = [
            {"x": rng.uniform(0, larguraTela), "y": rng.uniform(45, 190),
             "vel": rng.uniform(26, 48), "fase": rng.uniform(0, math.tau)}
            for _ in range(5)
        ]
        self._ultimoTempo = pygame.time.get_ticks()

    def _refazerCache(self, escala):
        self._escalaCache = escala
        if self._fundoOriginal:
            # 6% maior para permitir leve movimento panorâmico sem mostrar bordas
            tamanho = (round(larguraTela * 1.06 * escala), round(alturaTela * 1.06 * escala))
            self._fundo = pygame.transform.smoothscale(self._fundoOriginal, tamanho)
        self._fonteTitulo = pygame.font.SysFont("Arial", round(48 * escala), bold=True)
        self._fonteBotao = pygame.font.SysFont("Arial", round(36 * escala), bold=True)
        self._fontePequena = pygame.font.SysFont("Arial", round(18 * escala))

    @staticmethod
    def _paraCoordenadasDoJogo(posicao, escala, deslocamento):
        """converte posição do mouse (tela real) para o espaço 960x540"""
        return ((posicao[0] - deslocamento[0]) / escala, (posicao[1] - deslocamento[1]) / escala)

    def _atualizarAnimacao(self, agoraMs):
        dt = min(0.05, max(0.0, (agoraMs - self._ultimoTempo) / 1000.0))
        self._ultimoTempo = agoraMs
        t = agoraMs / 1000.0

        # Flutuação suave dos botões
        self.botao.y = self.botaoBase.y + round(math.sin(t * 2.6) * 3.5)
        self.botaoTutorial.y = self.botaoTutorialBase.y + round(math.sin(t * 2.6 + 0.8) * 3.5)

        for p in self._particulas:
            p["x"] += p["vx"] * dt
            p["y"] += (p["vy"] + math.sin(t * 2.2 + p["fase"]) * 14.0) * dt
            if p["x"] > larguraTela + 16:
                p["x"] = -16.0
                p["y"] = (p["y"] + 97) % alturaTela
            if p["y"] < -16:
                p["y"] = float(alturaTela + 12)
            elif p["y"] > alturaTela + 16:
                p["y"] = -12.0

        for b in self._passaros:
            b["x"] += b["vel"] * dt
            if b["x"] > larguraTela + 30:
                b["x"] = -30.0

    def tratarEvento(self, evento, escala, deslocamento):
        """retorna True quando o jogador quer começar"""
        if self.tutorialAberto:
            if evento.type == pygame.KEYDOWN:
                if evento.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d, pygame.K_TAB):
                    self._abaTutorial = 1 - self._abaTutorial
                elif evento.key in controles["confirmar"] or evento.key in controles["sair"]:
                    self.tutorialAberto = False
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                x, y = self._paraCoordenadasDoJogo(evento.pos, escala, deslocamento)
                if self._abaComandosRect.collidepoint(x, y):
                    self._abaTutorial = 0
                elif self._abaFasesRect.collidepoint(x, y):
                    self._abaTutorial = 1
                elif self._botaoVoltarRect.collidepoint(x, y):
                    self.tutorialAberto = False
            return False

        if evento.type == pygame.KEYDOWN and evento.key in controles["confirmar"]:
            return True
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            x, y = self._paraCoordenadasDoJogo(evento.pos, escala, deslocamento)
            if self.botao.collidepoint(x, y):
                return True
            if self.botaoTutorial.collidepoint(x, y):
                self.tutorialAberto = True
                self._abaTutorial = 0
        return False

    @staticmethod
    def _desenharBotao(hud, rect, rotulo, hover, coresNormal, coresHover, tamanhoTexto=3):
        bx, by, bw, bh = rect.x, rect.y, rect.w, rect.h
        corFundo, corBorda, corTopo, corBase, corSombra = coresHover if hover else coresNormal
        hud.fill((16, 14, 24), (bx - 2, by + 3, bw + 4, bh + 3))
        hud.fill((16, 14, 24), (bx - 3, by - 3, bw + 6, bh + 6))
        hud.fill(corBorda, (bx - 2, by - 2, bw + 4, bh + 4))
        hud.fill(corFundo, (bx, by, bw, bh))
        hud.fill(corTopo, (bx, by, bw, 3))
        hud.fill(corBase, (bx, by + bh - 3, bw, 3))
        offsetY = 12 if tamanhoTexto == 3 else 10
        telas.texto(hud, rotulo, rect.centerx, by + offsetY, tamanhoTexto, branco, corSombra, None, "centro")

    def _desenharAbaComandos(self, hud):
        comandos = (
            ("A / D  OU  ESQ / DIR", "MOVER PARA OS LADOS"),
            ("ESPACO / W / CIMA", "PULAR (2X NO AR) E NADAR"),
            ("S / BAIXO", "AGACHAR"),
            ("SHIFT", "USAR CANTIL DE AGUA (AMAZONIA)"),
            ("Q / X", "OLHAR PARA CIMA / BAIXO"),
            ("F11", "ALTERNAR TELA CHEIA"),
            ("ESC", "SAIR DO JOGO / FECHAR TUTORIAL"),
        )
        y = 124
        for tecla, acao in comandos:
            # Caixa pixel art da tecla
            hud.fill((16, 14, 24), (68, y, 272, 30))
            hud.fill((52, 50, 74), (70, y + 2, 268, 26))
            hud.fill((88, 86, 118), (70, y + 2, 268, 2))
            telas.texto(hud, tecla, 204, y + 7, 2, (255, 224, 110), (16, 14, 24), alinhar="centro")

            # Descrição do comando
            hud.fill((16, 14, 24), (352, y, 540, 30))
            hud.fill((30, 32, 52), (354, y + 2, 536, 26))
            telas.texto(hud, acao, 368, y + 7, 2, (235, 238, 248), (16, 14, 24))
            y += 38

        # Dicas de jogabilidade
        hud.fill((16, 14, 24), (68, 396, 824, 48))
        hud.fill((28, 42, 34), (70, 398, 820, 44))
        hud.fill((72, 138, 84), (70, 398, 820, 2))
        telas.texto(hud, "DICA: MOVER E PULAR CONSOMEM ENERGIA; FICAR PARADO RECUPERA.",
                    480, 405, 2, (168, 240, 168), (16, 14, 24), alinhar="centro")
        telas.texto(hud, "COLETE AGUA, ACAI E KITS PARA MANTER VIDA E ENERGIA ALTAS.",
                    480, 424, 2, (255, 232, 160), (16, 14, 24), alinhar="centro")

    def _desenharAbaFases(self, hud):
        fases = (
            (
                "1. CAATINGA - SECA EXTREMA",
                (190, 128, 52),
                (54, 38, 22),
                "OCORRE: CALOR DRENA VIDA, ENERGIA CAI AO MOVER, CACTOS E CALANGOS.",
                "OBJETIVO: COLETE AGUA ATE 100 POR CENTO E ALCANCE A PORTA DE SAIDA.",
            ),
            (
                "2. PAMPA - CHUVA E ENCHENTE",
                (70, 168, 224),
                (24, 42, 62),
                "OCORRE: NIVEL DA AGUA SOBE E DESCE, TRONCOS AFUNDAM E O2 CAI NA AGUA.",
                "OBJETIVO: NADE E PULE PELO MAPA SEM SE AFOGAR ATE A BANDEIRA FINAL.",
            ),
            (
                "3. AMAZONIA - QUEIMADAS E CHEFE",
                (76, 178, 88),
                (26, 48, 32),
                "OCORRE: ARVORES EM CHAMAS, ANIMAIS, BOLAS DE FOGO E O CHEFE TUPA-ACU.",
                "OBJETIVO: APAGUE 10 FOGOS COM SHIFT E DERROTE TUPA-ACU COM O CANTIL.",
            ),
        )
        y = 122
        for titulo, corBorda, corFundo, ocorre, objetivo in fases:
            hud.fill((16, 14, 24), (66, y, 828, 102))
            hud.fill(corBorda, (68, y + 2, 824, 98))
            hud.fill(corFundo, (70, y + 4, 820, 94))
            hud.fill((16, 14, 24), (70, y + 32, 820, 2))
            telas.texto(hud, titulo, 84, y + 10, 2, (255, 224, 110), (16, 14, 24))
            telas.texto(hud, ocorre, 84, y + 42, 2, (230, 236, 246), (16, 14, 24))
            telas.texto(hud, objetivo, 84, y + 68, 2, (165, 240, 175), (16, 14, 24))
            y += 110

    def _desenharTutorial(self, hud, mouse):
        hud.fill((8, 8, 20, 195), (0, 0, larguraTela, alturaTela))

        mx, my, mw, mh = 44, 22, 872, 496
        hud.fill((16, 14, 24, 250), (mx, my, mw, mh))
        hud.fill((22, 24, 42, 244), (mx + 2, my + 2, mw - 4, mh - 4))
        hud.fill((112, 112, 134), (mx + 2, my + 2, mw - 4, 2))
        hud.fill((112, 112, 134), (mx + 2, my + 2, 2, mh - 4))

        # Cabeçalho
        hud.fill((38, 36, 58), (mx + 4, my + 4, mw - 8, 38))
        hud.fill((16, 14, 24), (mx + 2, my + 42, mw - 4, 2))
        telas.texto(hud, "TUTORIAL", larguraTela // 2, my + 12, 3, (255, 220, 110), (16, 14, 24), alinhar="centro")

        # Abas
        for indice, rect, rotulo in (
            (0, self._abaComandosRect, "COMANDOS"),
            (1, self._abaFasesRect, "FASES E OBJETIVOS"),
        ):
            ativa = self._abaTutorial == indice
            hoverAba = rect.collidepoint(mouse)
            corBorda = (255, 220, 110) if ativa else ((160, 170, 200) if hoverAba else (88, 92, 120))
            corFundo = (58, 62, 94) if ativa else ((44, 46, 72) if hoverAba else (30, 32, 52))
            hud.fill((16, 14, 24), (rect.x - 2, rect.y - 2, rect.w + 4, rect.h + 4))
            hud.fill(corBorda, rect)
            hud.fill(corFundo, (rect.x + 2, rect.y + 2, rect.w - 4, rect.h - 4))
            telas.texto(hud, rotulo, rect.centerx, rect.y + 8, 2,
                        (255, 232, 140) if ativa else (210, 214, 230), (16, 14, 24), alinhar="centro")

        if self._abaTutorial == 0:
            self._desenharAbaComandos(hud)
        else:
            self._desenharAbaFases(hud)

        hoverVoltar = self._botaoVoltarRect.collidepoint(mouse)
        self._desenharBotao(
            hud, self._botaoVoltarRect, "VOLTAR", hoverVoltar,
            coresNormal=((132, 74, 38), (195, 136, 72), (168, 102, 56), (92, 48, 24), (32, 18, 10)),
            coresHover=((168, 96, 48), amarelo, (215, 144, 82), (118, 62, 28), (32, 18, 10)),
            tamanhoTexto=2,
        )

    def desenhar(self, superficie, escala=1.0, deslocamento=(0, 0)):
        if escala != self._escalaCache:
            self._refazerCache(escala)

        agoraMs = pygame.time.get_ticks()
        self._atualizarAnimacao(agoraMs)
        t = agoraMs / 1000.0
        deslocamentoX, deslocamentoY = deslocamento

        mouse = self._paraCoordenadasDoJogo(pygame.mouse.get_pos(), escala, deslocamento)

        if self._fundo:
            # Movimento panorâmico suave no fundo
            excessoX = self._fundo.get_width() - round(larguraTela * escala)
            excessoY = self._fundo.get_height() - round(alturaTela * escala)
            panX = round((0.5 + 0.45 * math.sin(t * 0.45)) * excessoX)
            panY = round((0.5 + 0.40 * math.cos(t * 0.35)) * excessoY)
            superficie.blit(self._fundo, (deslocamentoX - panX, deslocamentoY - panY))
        if not self._fundo:
            superficie.fill((180, 130, 80))

        # Pássaros animados voando ao fundo
        for b in self._passaros:
            bx = deslocamentoX + round(b["x"] * escala)
            by = deslocamentoY + round((b["y"] + math.sin(t * 3.0 + b["fase"]) * 5.0) * escala)
            asa = round(math.sin(t * 9.0 + b["fase"]) * 4 * escala)
            env = max(3, round(6 * escala))
            esp = max(1, round(2 * escala))
            pygame.draw.line(superficie, (36, 48, 42), (bx - env, by + asa), (bx, by), esp)
            pygame.draw.line(superficie, (36, 48, 42), (bx, by), (bx + env, by + asa), esp)

        # Folhas e partículas de luz flutuando
        for p in self._particulas:
            px = deslocamentoX + round(p["x"] * escala)
            py = deslocamentoY + round(p["y"] * escala)
            tam = max(2, round(p["tam"] * escala))
            if p["tipo"] == "folha":
                ang = math.sin(t * 3.0 + p["fase"]) * 2 * escala
                pygame.draw.ellipse(superficie, (76, 178, 72), (px, py, tam + round(abs(ang)), max(2, tam // 2 + 1)))
            else:
                pulso = 0.5 + 0.5 * math.sin(t * 4.0 + p["fase"])
                corBrilho = (255, round(215 + 35 * pulso), round(90 + 80 * pulso))
                pygame.draw.circle(superficie, corBrilho, (px, py), max(1, tam // 2))

        hud = self._hudMenu
        hud.fill((0, 0, 0, 0))
        cx = larguraTela // 2

        if not self._fundo:
            balancoTit = round(math.sin(t * 2.0) * 2) * 2
            telas.texto(hud, "ELNIGMA", cx, 130 + balancoTit, 6, (255, 220, 70), (110, 50, 15), None, "centro")

        if self.tutorialAberto:
            self._desenharTutorial(hud, mouse)
        else:
            pulsoBorda = 0.5 + 0.5 * math.sin(t * 4.0)
            bordaVerde = (round(145 + 65 * pulsoBorda), round(215 + 25 * pulsoBorda), round(85 + 25 * pulsoBorda))
            bordaAzul = (round(125 + 55 * pulsoBorda), round(185 + 35 * pulsoBorda), round(225 + 25 * pulsoBorda))

            self._desenharBotao(
                hud, self.botao, "INICIAR", self.botao.collidepoint(mouse),
                coresNormal=((55, 120, 45), bordaVerde, (88, 165, 72), (36, 86, 30), (18, 42, 16)),
                coresHover=((95, 180, 65), amarelo, (135, 215, 95), (62, 130, 42), (18, 42, 16)),
            )
            self._desenharBotao(
                hud, self.botaoTutorial, "TUTORIAL", self.botaoTutorial.collidepoint(mouse),
                coresNormal=((44, 86, 136), bordaAzul, (78, 136, 198), (28, 56, 94), (16, 26, 44)),
                coresHover=((68, 122, 186), amarelo, (112, 174, 232), (42, 82, 132), (16, 26, 44)),
            )

            brilhoDica = round(205 + 50 * (0.5 + 0.5 * math.sin(t * 3.2)))
            telas.texto(hud, "OU PRESSIONE ENTER PARA INICIAR", cx, self.botaoBase.bottom + 14, 2,
                        (brilhoDica, brilhoDica, brilhoDica), (16, 14, 24), None, "centro")

        tamanhoFinal = (round(larguraTela * escala), round(alturaTela * escala))
        superficie.blit(pygame.transform.scale(hud, tamanhoFinal), deslocamento)

    def desenharTutorial(self, superficie, escala=1.0, deslocamento=(0, 0)):
        """Desenha apenas a janela de tutorial sobre a tela atual (usado durante as fases)."""
        if escala != self._escalaCache:
            self._refazerCache(escala)
        mouse = self._paraCoordenadasDoJogo(pygame.mouse.get_pos(), escala, deslocamento)
        hud = self._hudMenu
        hud.fill((0, 0, 0, 0))
        self._desenharTutorial(hud, mouse)
        tamanhoFinal = (round(larguraTela * escala), round(alturaTela * escala))
        superficie.blit(pygame.transform.scale(hud, tamanhoFinal), deslocamento)
