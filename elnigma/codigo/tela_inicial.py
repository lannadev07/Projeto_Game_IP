import os

import pygame

from codigo.configuracoes import alturaTela, controles, larguraTela

pastaRecursos = os.path.join(os.path.dirname(__file__), "..", "recursos")
caminhoFundoTitulo = os.path.join(pastaRecursos, "fundos", "fundo_titulo.png")

branco = (255, 255, 255)
amarelo = (255, 220, 70)


def _carregarFundo():
    try:
        return pygame.image.load(caminhoFundoTitulo).convert()
    except (pygame.error, FileNotFoundError):
        return None


class TelaInicial:
    """tela de título (botão INICIAR ou ENTER).
    Igual ao resto do jogo: tudo é desenhado no tamanho final da tela."""

    def __init__(self):
        self.botao = pygame.Rect(0, 0, 280, 70)
        self.botao.center = (larguraTela // 2, 455)
        self._fundoOriginal = _carregarFundo()
        self._escalaCache = None
        self._fundo = None
        self._fonteTitulo = None
        self._fonteBotao = None
        self._fontePequena = None

    def _refazerCache(self, escala):
        self._escalaCache = escala
        if self._fundoOriginal:
            tamanho = (round(larguraTela * escala), round(alturaTela * escala))
            self._fundo = pygame.transform.smoothscale(self._fundoOriginal, tamanho)
        self._fonteTitulo = pygame.font.SysFont("Arial", round(48 * escala), bold=True)
        self._fonteBotao = pygame.font.SysFont("Arial", round(36 * escala), bold=True)
        self._fontePequena = pygame.font.SysFont("Arial", round(18 * escala))

    @staticmethod
    def _paraCoordenadasDoJogo(posicao, escala, deslocamento):
        """converte posição do mouse (tela real) para o espaço 960x540"""
        return ((posicao[0] - deslocamento[0]) / escala, (posicao[1] - deslocamento[1]) / escala)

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
        deslocamentoX, deslocamentoY = deslocamento

        def ret(r):
            return pygame.Rect(deslocamentoX + round(r.x * escala), deslocamentoY + round(r.y * escala),
                               round(r.w * escala), round(r.h * escala))

        mouse = self._paraCoordenadasDoJogo(pygame.mouse.get_pos(), escala, deslocamento)

        if self._fundo:
            superficie.blit(self._fundo, deslocamento)
        else:
            superficie.fill((180, 130, 80))
            titulo = self._fonteTitulo.render("ELNIGMA", True, branco)
            superficie.blit(titulo, titulo.get_rect(center=(deslocamentoX + round(larguraTela / 2 * escala),
                                                            deslocamentoY + round(160 * escala))))

        if self.botao.collidepoint(mouse):
            corFundo, corBorda = (90, 170, 60), amarelo
        else:
            corFundo, corBorda = (55, 120, 45), (150, 230, 90)

        botao = ret(self.botao)
        pygame.draw.rect(superficie, corFundo, botao, border_radius=round(14 * escala))
        pygame.draw.rect(superficie, corBorda, botao, width=max(1, round(4 * escala)),
                         border_radius=round(14 * escala))
        texto = self._fonteBotao.render("INICIAR", True, branco)
        superficie.blit(texto, texto.get_rect(center=botao.center))

        dica = self._fontePequena.render("ou pressione ENTER", True, branco)
        superficie.blit(dica, dica.get_rect(center=(deslocamentoX + round(larguraTela / 2 * escala),
                                                    deslocamentoY + round(505 * escala))))