import sys

import pygame

from codigo.coletaveis import tiposColetaveis
from codigo.configuracoes import alturaTela, controles, iniciarTelaCheia, larguraTela, quadrosPorSegundo
from codigo.fase import FaseAmazonia, FaseCaatinga, FasePampa
from codigo.inventario import Inventario
from codigo.jogador import Jogador
from codigo.telas.hud import Painel
from codigo.telas.tela_inicial import TelaInicial
from codigo.menu_dev import MenuDev
from codigo.introducao import executar_introducao
from codigo import audio

#ordem das fases(atuais)
ordemFases = (FaseCaatinga,FasePampa,FaseAmazonia)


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
        audio.preparar()
        pygame.init()
        audio.iniciar()
        pygame.display.set_caption("ElNigma")
        self.relogio = pygame.time.Clock()
        self.rodando = True
        self.morto = False
        self.vitoria = False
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
        self.menuDev = MenuDev()
        self.painel = Painel(self.inventario, tiposColetaveis)
        self.jogador = Jogador(0, 0, self.inventario)
        self.jogador.definirEscalaDesenho(self.escala)
        self.indiceFase = 0
        self.fase = None
        self.musicaIniciada = False

    #fases
    def _iniciarFase(self, indice):

        self.indiceFase = indice
        classeFase = ordemFases[indice]
        self.fase = classeFase(self.jogador) if classeFase is FasePampa else classeFase()
        self._atualizarAreaVisivel()
        self.jogador.renascer(*self.fase.pontoInicial)   # (também enche a vida)
        self.estado = "jogando"
        if not self.musicaIniciada:
            audio.musica_iniciar()
            self.musicaIniciada = True
        self.morto = False
        self.vitoria = False
        self._atualizarMouse()

    def _reiniciarFase(self):
        """morreu ou venceu: tenta a mesma fase de novo"""
        self.inventario.itens.clear()
        self._iniciarFase(self.indiceFase)

    def _voltarAoMenu(self):
        self.inventario.itens.clear()
        self.fase = None
        self.estado = "menu"
        self.morto = False
        self.vitoria = False
        self.menuDev.aberto = False
        self.telaInicial.tutorialAberto = False
        self._atualizarMouse()

    def _rectBotaoTentarNovamente(self):
        return self.painel.retanguloBotaoMorte(self.escala, self.deslocamento)

    def _proximaFase(self):
        self._iniciarFase((self.indiceFase + 1) % len(ordemFases))

    def _pularParaFase(self, numero, irParaFim=False):
        self.inventario.itens.clear()
        self._iniciarFase(numero - 1)
        if irParaFim and hasattr(self.fase, "irParaFim"):
            self.fase.irParaFim(self.jogador)

    def _irParaSucessoBoss(self):
        self.inventario.itens.clear()
        self._iniciarFase(2)
        if hasattr(self.fase, "irParaFim"):
            self.fase.irParaFim(self.jogador)
        if getattr(self.fase, "boss", None) is not None:
            self.fase.boss.vida = 0.0
            self.fase.boss.derrotado = True
        self.vitoria = True
        self.painel.reiniciarVitoria(round(getattr(self.fase, "_tempo", 0)))
        self._atualizarMouse()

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
        # mantém o cursor visível também durante o jogo para acessar o menu dev
        pygame.mouse.set_visible(True)

    def _atualizarAreaVisivel(self):
        larguraJanela, alturaJanela = self.tela.get_size()
        self.escala = min(larguraJanela / larguraTela, alturaJanela / alturaTela)
        self.tamanhoVisivel = (round(larguraTela * self.escala), round(alturaTela * self.escala))
        self.deslocamento = ((larguraJanela - self.tamanhoVisivel[0]) // 2,
                             (alturaJanela - self.tamanhoVisivel[1]) // 2)
        if hasattr(self, "jogador"):
            escala_jogador = 1 / self.fase.ESCALA_VISUAL if isinstance(self.fase, FasePampa) else self.escala
            self.jogador.definirEscalaDesenho(escala_jogador)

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
            elif evento.type == pygame.KEYDOWN and evento.key in controles["telaCheia"]:
                self.alternarTelaCheia()
            else:
                if self.estado != "menu":
                    if self.telaInicial.tutorialAberto:
                        self.telaInicial.tratarEvento(evento, self.escala, self.deslocamento)
                        continue
                    acaoDev = self.menuDev.tratarEvento(evento, self.escala, self.deslocamento)
                    if acaoDev is not None:
                        self._atualizarMouse()
                        if acaoDev == "tutorial":
                            self.telaInicial.tutorialAberto = True
                        elif acaoDev == "voltar_menu":
                            self._voltarAoMenu()
                        elif acaoDev == "boss_vitoria":
                            self._irParaSucessoBoss()
                        elif isinstance(acaoDev, tuple) and acaoDev[0] == "fase":
                            irParaFim = acaoDev[2] if len(acaoDev) > 2 else False
                            self._pularParaFase(acaoDev[1], irParaFim=irParaFim)
                        continue

                if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                    if self.morto and self._rectBotaoTentarNovamente().collidepoint(evento.pos):
                        self._reiniciarFase()
                    elif self.vitoria:
                        rectJogar, rectMenu = self.painel.retangulosBotoesVitoria(self.escala, self.deslocamento)
                        if rectJogar.collidepoint(evento.pos):
                            self.inventario.itens.clear()
                            self._iniciarFase(0)
                        elif rectMenu.collidepoint(evento.pos):
                            self._voltarAoMenu()
                elif evento.type == pygame.KEYDOWN:
                    if evento.key in controles["sair"]:
                        if self.estado == "menu" and self.telaInicial.tutorialAberto:
                            self.telaInicial.tutorialAberto = False
                            continue
                        self.rodando = False
                    elif self.morto:
                        if evento.key in controles["confirmar"]:
                            self._reiniciarFase()
                    elif self.vitoria:
                        if evento.key in controles["confirmar"]:
                            self.inventario.itens.clear()
                            self._iniciarFase(0)

                    elif (
                        isinstance(self.fase, (FaseCaatinga, FasePampa))
                        and self.fase.estado == "fim"
                    ):
                        if evento.key in controles["confirmar"]:
                            pass

                    elif self.estado == "jogando":
                        if evento.key in controles["pular"]:
                            if isinstance(self.fase, FasePampa):
                                self.fase.registrarPulo(evento.key)
                            else:
                                self.jogador.pular(evento.key)
                        elif evento.key in controles["usarCantil"] and hasattr(self.fase, "usarCantil"):
                            self.fase.usarCantil(self.jogador)
                        elif evento.key in controles["proximaFase"]:
                            self._proximaFase()

                if self.estado == "menu" and self.telaInicial.tratarEvento(evento, self.escala, self.deslocamento):
                    executar_introducao(self.tela)
                    pygame.event.clear()
                    self._iniciarFase(0)

    def _atualizar(self):
        if self.estado != "jogando" or self.morto or self.vitoria or self.menuDev.aberto or self.telaInicial.tutorialAberto:
            return
        if not isinstance(self.fase, FasePampa):
            self.jogador.lerTeclas(pygame.key.get_pressed())
        self.fase.atualizar(self.jogador)
        if self.jogador.vida <= 0:
            audio.tocar("derrota")
            self.morto = True
            self.painel.reiniciarMorte()
            self._atualizarMouse()
            return
        if self.fase.concluida(self.jogador):
            if self.indiceFase == len(ordemFases) - 1:
                self.vitoria = True
                self.painel.reiniciarVitoria(round(getattr(self.fase, "_tempo", 0)))
                self._atualizarMouse()
                return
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
            if not isinstance(self.fase, FasePampa) and getattr(self.fase, "estado", "jogando") != "fim":
                self.jogador.desenhar(self.tela, self.escala, deslocamentoMundo)
            self.painel.desenhar(
                self.tela, self.escala, self.deslocamento, self.jogador,
                getattr(self.fase, "sobrevivencia", None),
                oxigenio=getattr(self.fase, "oxigenio", None),
                fogosApagados=getattr(self.fase, "fogosApagados", None),
                metaFogos=getattr(self.fase, "metaFogos", 15),
            )
            if self.morto:
                self.painel.desenharMorte(self.tela, self.escala, self.deslocamento)
            elif self.vitoria:
                self.painel.desenharVitoria(self.tela, self.escala, self.deslocamento)
            if self.telaInicial.tutorialAberto:
                self.telaInicial.desenharTutorial(self.tela, self.escala, self.deslocamento)
            self.menuDev.desenhar(self.tela, self.escala, self.deslocamento)
        self.tela.set_clip(None)
        pygame.display.flip()