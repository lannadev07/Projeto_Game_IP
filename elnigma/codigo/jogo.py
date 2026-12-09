import sys

import pygame

from codigo.coletaveis import tiposColetaveis
from codigo.configuracoes import alturaTela, controles, iniciarTelaCheia, larguraTela, quadrosPorSegundo
from codigo.fase import FaseAmazonia, FaseCaatinga
from codigo.inventario import Inventario
from codigo.jogador import Jogador
from codigo.painel import Painel
from codigo.tela_inicial import TelaInicial
from codigo.introducao import executar_introducao

#ordem das fases(atuais)
ordemFases = (FaseCaatinga, FaseAmazonia)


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
        pygame.display.set_caption("ElNigma")
        self.relogio = pygame.time.Clock()
        self.rodando = True
        self.morto = False
        self.estado = "menu"        #pode estar "menu" ou "jogando"

        #jogo roda em 960x540, aqui calcula o quanto ampliar
        # (se sobrar espaço fica com borda preta)
        self.telaCheia = iniciarTelaCheia
        self.escala = 1.0
        self.deslocamento = (0, 0)
        self.tamanhoVisivel = (larguraTela, alturaTela)
        self._criarJanela()

        self.inventario = Inventario()
        self.telaInicial = TelaInicial()
        self.painel = Painel(self.inventario, tiposColetaveis)
        self.jogador = Jogador(0, 0, self.inventario)
        self.jogador.definirEscalaDesenho(self.escala)
        self.indiceFase = 0
        self.fase = None

    #fases
    def _iniciarFase(self, indice):
        self.indiceFase = indice
        self.fase = ordemFases[indice]()
        self.jogador.renascer(*self.fase.pontoInicial)   # (também enche a vida)
        self.estado = "jogando"
        self.morto = False
        self._atualizarMouse()

    def _reiniciarFase(self):
        """morreu: tenta a mesma fase de novo"""
        self.inventario.itens.clear()
        self._iniciarFase(self.indiceFase)

    def _rectBotaoTentarNovamente(self):
        return self.painel.retanguloBotaoMorte(self.escala, self.deslocamento)

    def _proximaFase(self):
        self._iniciarFase((self.indiceFase + 1) % len(ordemFases))

    # janela
    def _criarJanela(self):
        if self.telaCheia:
            # (0,0) pega a resolução do monitor
            self.tela = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.tela = pygame.display.set_mode((larguraTela, alturaTela), pygame.RESIZABLE)
        self._atualizarMouse()
        self._atualizarAreaVisivel()

    def _atualizarMouse(self):
        # no menu e na tela de morte o mouse aparece sempre (tem botão)
        pygame.mouse.set_visible(self.estado == "menu" or self.morto or not self.telaCheia)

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
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if self.morto and self._rectBotaoTentarNovamente().collidepoint(evento.pos):
                    self._reiniciarFase()
            elif evento.type == pygame.KEYDOWN:
                if evento.key in controles["sair"]:
                    self.rodando = False
                elif evento.key in controles["telaCheia"]:
                    self.alternarTelaCheia()
                elif self.morto:
                    if evento.key in controles["confirmar"]:
                        self._reiniciarFase()
                elif self.estado == "jogando":
                    if evento.key in controles["pular"]:
                        self.jogador.pular()
                    elif evento.key in controles["proximaFase"]:
                        self._proximaFase()

    
            if self.estado == "menu" and self.telaInicial.tratarEvento(evento, self.escala, self.deslocamento):
                executar_introducao(self.tela)
                pygame.event.clear()   # descarta cliques/teclas que sobraram da introdução
                self._iniciarFase(0)



    def _atualizar(self):
        if self.estado != "jogando" or self.morto:
            return
        self.jogador.lerTeclas(pygame.key.get_pressed())
        self.fase.atualizar(self.jogador)
        if self.jogador.vida <= 0:
            self.morto = True
            self._atualizarMouse()
            return
        if self.fase.concluida(self.jogador):
            self._proximaFase()

    def _desenhar(self):
        self.tela.fill((0, 0, 0))
        #tudo é cortado na área visível, senão o cenário vaza pras bordas pretas
        self.tela.set_clip(pygame.Rect(self.deslocamento, self.tamanhoVisivel))
        if self.estado == "menu":
            self.telaInicial.desenhar(self.tela, self.escala, self.deslocamento)
        else:
            # o jogador é desenhado em coordenadas do mundo, ent desconta a câmera
            deslocamentoMundo = (self.deslocamento[0] - self.fase.camera * self.escala, self.deslocamento[1])

            #desenha direto no tamanho final pra nao ficar borrado
            self.fase.desenhar(self.tela, self.escala, self.deslocamento)
            self.jogador.desenhar(self.tela, self.escala, deslocamentoMundo)
            self.painel.desenhar(self.tela, self.escala, self.deslocamento, self.jogador,
                                 getattr(self.fase, "sobrevivencia", None))
            if self.morto:
                self.painel.desenharMorte(self.tela, self.escala, self.deslocamento)
        self.tela.set_clip(None)
        pygame.display.flip()