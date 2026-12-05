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
        self.morto = False

    def _reiniciarFase(self):
        self.inventario = Inventario()
        self.fase = FaseAmazonia()
        self.jogador = Jogador(*self.fase.pontoInicial, self.inventario)
        self.painel = Painel(self.inventario, tiposColetaveis)
        self.jogador.definirEscalaDesenho(self.escala)
        self.morto = False
        pygame.mouse.set_visible(not self.telaCheia)

    def _rectBotaoTentarNovamente(self):
        largura = round(230 * self.escala)
        altura = round(48 * self.escala)
        cx = self.deslocamento[0] + round((larguraTela / 2) * self.escala)
        cy = self.deslocamento[1] + round((alturaTela / 2 + 54) * self.escala)
        return pygame.Rect(cx - largura // 2, cy - altura // 2, largura, altura)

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
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if self.morto and self._rectBotaoTentarNovamente().collidepoint(evento.pos):
                    self._reiniciarFase()
            elif evento.type == pygame.KEYDOWN:
                if evento.key in controles["sair"]:
                    self.rodando = False
                elif evento.key in controles["telaCheia"]:
                    self.alternarTelaCheia()
                elif self.morto and evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self._reiniciarFase()
                elif not self.morto and evento.key in controles["pular"]:
                    self.jogador.pular()

    def _atualizar(self):
        if self.morto:
            return
        self.jogador.lerTeclas(pygame.key.get_pressed())
        self.fase.atualizar(self.jogador)
        if self.jogador.vida <= 0:
            self.morto = True
            pygame.mouse.set_visible(True)

    def _desenhar(self):
        self.tela.fill((0, 0, 0))
        # desenha direto no tamanho final pra nao ficar borrado
        self.fase.desenhar(self.tela, self.escala, self.deslocamento)
        self.jogador.desenhar(self.tela, self.escala, self.deslocamento, self.fase.cameraX)
        self.painel.desenhar(self.tela, self.escala, self.deslocamento, self.jogador)
        if self.morto:
            self._desenharTelaMorte()
        pygame.display.flip()

    def _desenharTelaMorte(self):
        escurecer = pygame.Surface(self.tamanhoVisivel, pygame.SRCALPHA)
        escurecer.fill((10, 6, 6, 175))
        self.tela.blit(escurecer, self.deslocamento)

        cx = self.deslocamento[0] + round((larguraTela / 2) * self.escala)
        cy = self.deslocamento[1] + round((alturaTela / 2 - 36) * self.escala)

        fonteTitulo = pygame.font.Font(None, max(24, round(76 * self.escala)))
        texto = "Você Morreu!"
        sombra = fonteTitulo.render(texto, True, (20, 6, 6))
        titulo = fonteTitulo.render(texto, True, (240, 62, 68))
        rectTitulo = titulo.get_rect(center=(cx, cy))
        self.tela.blit(sombra, rectTitulo.move(max(2, round(3 * self.escala)), max(2, round(3 * self.escala))))
        self.tela.blit(titulo, rectTitulo)

        # Botão Tente Novamente
        rectBotao = self._rectBotaoTentarNovamente()
        mouseSobre = rectBotao.collidepoint(pygame.mouse.get_pos())
        b = max(2, round(3 * self.escala))
        corFundo = (58, 176, 86) if mouseSobre else (42, 138, 66)
        corBrilho = (140, 228, 104) if mouseSobre else (96, 198, 92)

        pygame.draw.rect(self.tela, (20, 14, 10), rectBotao)
        pygame.draw.rect(self.tela, corFundo, rectBotao.inflate(-b * 2, -b * 2))
        pygame.draw.rect(self.tela, corBrilho, (rectBotao.x + b, rectBotao.y + b, rectBotao.w - b * 2, max(2, round(4 * self.escala))))

        fonteBotao = pygame.font.Font(None, max(16, round(30 * self.escala)))
        rotulo = fonteBotao.render("Tente Novamente", True, (255, 250, 235))
        self.tela.blit(rotulo, rotulo.get_rect(center=rectBotao.center))
