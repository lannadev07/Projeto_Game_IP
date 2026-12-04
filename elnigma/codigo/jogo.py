import sys

import pygame

from codigo.coletaveis import tiposColetaveis
from codigo.configuracoes import alturaTela, controles, iniciarTelaCheia, larguraTela, quadrosPorSegundo
from codigo.fase import FaseAmazonia
from codigo.inventario import Inventario
from codigo.jogador import Jogador
from codigo.painel import Painel


def _usarResolucaoReal():
    """no windows com zoom 125%/150% o pygame pegava a resolução errada, isso arruma"""
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass


class Jogo:
    def __init__(self):
        _usarResolucaoReal()
        pygame.init()
        pygame.display.set_caption("Eleninho - Amazônia")
        self.relogio = pygame.time.Clock()
        self.rodando = True

        # jogo roda em 960x540, aqui calcula o quanto ampliar
        # (se sobrar espaço fica com borda preta)
        self.telaCheia = iniciarTelaCheia
        self.escala = 1.0
        self.deslocamento = (0, 0)
        self.tamanhoVisivel = (larguraTela, alturaTela)
        self._criarJanela()

        self.inventario = Inventario()
        self.fase = FaseAmazonia()
        self.jogador = Jogador(*self.fase.pontoInicial, self.inventario)
        self.painel = Painel(self.inventario, tiposColetaveis)
        self.jogador.definirEscalaDesenho(self.escala)

    # janela
    def _criarJanela(self):
        if self.telaCheia:
            # (0,0) pega a resolução do monitor
            self.tela = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.tela = pygame.display.set_mode((larguraTela, alturaTela), pygame.RESIZABLE)
        pygame.mouse.set_visible(not self.telaCheia)
        self._atualizarAreaVisivel()

    def _atualizarAreaVisivel(self):
        larguraJanela, alturaJanela = self.tela.get_size()
        self.escala = min(larguraJanela / larguraTela, alturaJanela / alturaTela)
        self.tamanhoVisivel = (round(larguraTela * self.escala), round(alturaTela * self.escala))
        self.deslocamento = ((larguraJanela - self.tamanhoVisivel[0]) // 2,
                             (alturaJanela - self.tamanhoVisivel[1]) // 2)
        if hasattr(self, "jogador"):
            self.jogador.definirEscalaDesenho(self.escala)

    def alternarTelaCheia(self):
        self.telaCheia = not self.telaCheia
        self._criarJanela()

    # laço principal
    def executar(self):
        while self.rodando:
            self._tratarEventos()
            self._atualizar()
            self._desenhar()
            self.relogio.tick(quadrosPorSegundo)
        pygame.quit()

    def _tratarEventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.rodando = False
            elif evento.type in (pygame.VIDEORESIZE, pygame.WINDOWSIZECHANGED):
                if not self.telaCheia:
                    self.tela = pygame.display.get_surface()
                    self._atualizarAreaVisivel()
            elif evento.type == pygame.KEYDOWN:
                if evento.key in controles["sair"]:
                    self.rodando = False
                elif evento.key in controles["telaCheia"]:
                    self.alternarTelaCheia()
                elif evento.key in controles["pular"]:
                    self.jogador.pular()

    def _atualizar(self):
        self.jogador.lerTeclas(pygame.key.get_pressed())
        self.fase.atualizar(self.jogador)

    def _desenhar(self):
        self.tela.fill((0, 0, 0))
        # desenha direto no tamanho final pra nao ficar borrado
        self.fase.desenhar(self.tela, self.escala, self.deslocamento)
        self.jogador.desenhar(self.tela, self.escala, self.deslocamento)
        self.painel.desenhar(self.tela, self.escala, self.deslocamento)
        pygame.display.flip()
