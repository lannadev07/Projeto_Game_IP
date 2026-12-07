import pygame

from codigo.configuracoes import alturaTela, larguraTela


class Painel:
    """HUD estilizado com ícones pixel art dos coletáveis e barras de Vida e Energia
    (na Caatinga a segunda barra é a Hidratação)."""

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
        self._painelStatus = None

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
        pygame.draw.line(painel, (86, 140, 68, 200), (round(12 * escala), yDiv), (largura - round(12 * escala), yDiv), max(1, round(2 * escala)))

        self._painelFundo = painel
        self._painelStatus = self._criarMoldura(round(230 * escala), round(76 * escala), escala)

    def desenhar(self, superficie, escala=1.0, deslocamento=(0, 0), jogador=None, sobrevivencia=None):
        """Desenha no tamanho real da tela para manter texto, barras e ícones nítidos.
        jogador = mostra a barra de vida. sobrevivencia = (só na Caatinga) mostra a
        hidratação no lugar da energia."""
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
            self._desenharStatus(superficie, escala, ponto, jogador, sobrevivencia)

    # barras
    @staticmethod
    def _corVida(vida):
        if vida > 50:
            return (80, 200, 90)
        if vida > 25:
            return (240, 200, 50)
        return (220, 50, 50)      # perigo

    def _desenharStatus(self, superficie, escala, ponto, jogador, sobrevivencia):
        superficie.blit(self._painelStatus, ponto(196, 10))
        self._desenharBarra(superficie, escala, ponto(208, 22), 206, 16, jogador.vida / jogador.vidaMax,
                            self._corVida(jogador.vida), f"Vida {round(jogador.vida)}%")
        if sobrevivencia is not None:
            self._desenharBarra(superficie, escala, ponto(208, 44), 206, 16, sobrevivencia.hidratacao / 100,
                                (60, 150, 255), f"Hidratação {round(sobrevivencia.hidratacao)}%")
            if sobrevivencia.hidratado:
                texto = self.fonteBarra.render("Saída liberada!", True, (255, 230, 90))
                superficie.blit(texto, ponto(208, 64))
        else:
            self._desenharBarra(superficie, escala, ponto(208, 44), 206, 16, jogador.energia / jogador.energiaMax,
                                (240, 200, 50), f"Energia {round(jogador.energia)}%")

    def _desenharBarra(self, superficie, escala, posicao, largura, altura, fracao, cor, texto):
        ret = pygame.Rect(posicao[0], posicao[1], round(largura * escala), round(altura * escala))
        borda = max(1, round(2 * escala))
        pygame.draw.rect(superficie, (14, 10, 8), ret.inflate(borda * 2, borda * 2))
        pygame.draw.rect(superficie, (60, 60, 60), ret)
        cheio = pygame.Rect(ret.x, ret.y, round(ret.width * max(0.0, min(1.0, fracao))), ret.height)
        if cheio.width > 0:
            pygame.draw.rect(superficie, cor, cheio)
        sombra = self.fonteBarra.render(texto, True, (0, 0, 0))
        rotulo = self.fonteBarra.render(texto, True, (255, 255, 255))
        pos = (ret.x + round(6 * escala), ret.centery)
        superficie.blit(sombra, sombra.get_rect(midleft=(pos[0] + 1, pos[1] + 1)))
        superficie.blit(rotulo, rotulo.get_rect(midleft=pos))

    # tela de morte
    def retanguloBotaoMorte(self, escala, deslocamento):
        """o botão 'tentar novamente' em coordenadas reais da tela (pro clique do mouse)"""
        r = self.botaoMorte
        return pygame.Rect(deslocamento[0] + round(r.x * escala), deslocamento[1] + round(r.y * escala),
                           round(r.w * escala), round(r.h * escala))

    def desenharMorte(self, superficie, escala=1.0, deslocamento=(0, 0)):
        self._criarRecursos(escala)
        veu = pygame.Surface((round(larguraTela * escala), round(alturaTela * escala)), pygame.SRCALPHA)
        veu.fill((0, 0, 0, 150))
        superficie.blit(veu, deslocamento)

        centroX = deslocamento[0] + round(larguraTela / 2 * escala)
        texto = self.fonteMorte.render("Você não sobreviveu", True, (255, 255, 255))
        superficie.blit(texto, texto.get_rect(center=(centroX, deslocamento[1] + round(250 * escala))))

        botao = self.retanguloBotaoMorte(escala, deslocamento)
        if botao.collidepoint(pygame.mouse.get_pos()):
            corFundo, corBorda = (90, 170, 60), (255, 220, 70)
        else:
            corFundo, corBorda = (55, 120, 45), (150, 230, 90)
        pygame.draw.rect(superficie, corFundo, botao, border_radius=round(12 * escala))
        pygame.draw.rect(superficie, corBorda, botao, width=max(1, round(4 * escala)), border_radius=round(12 * escala))
        rotulo = self.fonteBotao.render("TENTAR NOVAMENTE", True, (255, 255, 255))
        superficie.blit(rotulo, rotulo.get_rect(center=botao.center))
        dica = self.fonteBarra.render("ou pressione ENTER", True, (255, 255, 255))
        superficie.blit(dica, dica.get_rect(center=(centroX, botao.bottom + round(20 * escala))))
