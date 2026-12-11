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
        self.botaoBase = pygame.Rect(0, 0, 250, 56)
        self.botaoBase.center = (larguraTela // 2, 456)
        self.botao = pygame.Rect(self.botaoBase)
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

        # Flutuação suave do botão INICIAR
        self.botao.y = self.botaoBase.y + round(math.sin(t * 2.6) * 3.5)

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
        if evento.type == pygame.KEYDOWN and evento.key in controles["confirmar"]:
            return True
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            x, y = self._paraCoordenadasDoJogo(evento.pos, escala, deslocamento)
            return self.botao.collidepoint(x, y)
        return False

    def desenhar(self, superficie, escala=1.0, deslocamento=(0, 0)):
        if escala != self._escalaCache:
            self._refazerCache(escala)

        agoraMs = pygame.time.get_ticks()
        self._atualizarAnimacao(agoraMs)
        t = agoraMs / 1000.0
        deslocamentoX, deslocamentoY = deslocamento

        def ret(r):
            return pygame.Rect(deslocamentoX + round(r.x * escala), deslocamentoY + round(r.y * escala),
                               round(r.w * escala), round(r.h * escala))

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

        hover = self.botao.collidepoint(mouse)
        pulsoBorda = 0.5 + 0.5 * math.sin(t * 4.0)
        if hover:
            corFundo, corBorda = (95, 180, 65), amarelo
        else:
            corFundo = (55, 120, 45)
            corBorda = (round(145 + 65 * pulsoBorda), round(215 + 25 * pulsoBorda), round(85 + 25 * pulsoBorda))

        # Botão e textos em pixel art limpo (escala 1:1 com 960x540, sem contorno pesado)
        hud = self._hudMenu
        hud.fill((0, 0, 0, 0))
        cx = larguraTela // 2
        bw, bh = self.botao.w, self.botao.h
        bx, by = self.botao.x, self.botao.y

        if not self._fundo:
            balancoTit = round(math.sin(t * 2.0) * 2) * 2
            telas.texto(hud, "ELNIGMA", cx, 130 + balancoTit, 6, (255, 220, 70), (110, 50, 15), None, "centro")

        # Moldura pixel art com relevo sutil (topo iluminado, base sombreada)
        hud.fill((16, 14, 24), (bx - 2, by + 3, bw + 4, bh + 3))
        hud.fill((16, 14, 24), (bx - 3, by - 3, bw + 6, bh + 6))
        hud.fill(corBorda, (bx - 2, by - 2, bw + 4, bh + 4))
        hud.fill(corFundo, (bx, by, bw, bh))
        corTopo = (135, 215, 95) if hover else (88, 165, 72)
        corBase = (62, 130, 42) if hover else (36, 86, 30)
        hud.fill(corTopo, (bx, by, bw, 3))
        hud.fill(corBase, (bx, by + bh - 3, bw, 3))

        telas.texto(hud, "INICIAR", cx, by + 13, 3, branco, (18, 42, 16), None, "centro")

        brilhoDica = round(205 + 50 * (0.5 + 0.5 * math.sin(t * 3.2)))
        telas.texto(hud, "OU PRESSIONE ENTER", cx, by + bh + 14, 2,
                    (brilhoDica, brilhoDica, brilhoDica), (16, 14, 24), None, "centro")

        tamanhoFinal = (round(larguraTela * escala), round(alturaTela * escala))
        superficie.blit(pygame.transform.scale(hud, tamanhoFinal), deslocamento)
