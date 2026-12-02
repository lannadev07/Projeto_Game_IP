import pygame


class Painel:
    """HUD com o contador de itens"""

    def __init__(self, inventario, tiposColetaveis):
        self.inventario = inventario
        self.tiposColetaveis = tiposColetaveis
        self._escala = None
        self.fonte = None
        self.fonteTitulo = None

    def _criarFontes(self, escala):
        if escala != self._escala:
            self._escala = escala
            self.fonte = pygame.font.Font(None, round(28 * escala))
            self.fonteTitulo = pygame.font.Font(None, round(32 * escala))

    def desenhar(self, superficie, escala=1.0, deslocamento=(0, 0)):
        """desenha no tamanho real da tela pro texto nao ficar borrado"""
        self._criarFontes(escala)
        deslocamentoX, deslocamentoY = deslocamento

        def ponto(x, y):
            return (deslocamentoX + round(x * escala), deslocamentoY + round(y * escala))

        alturaLinha = 28
        largura = 180
        altura = 40 + alturaLinha * len(self.tiposColetaveis)
        fundoPainel = pygame.Surface((round(largura * escala), round(altura * escala)), pygame.SRCALPHA)
        fundoPainel.fill((0, 0, 0, 150))
        superficie.blit(fundoPainel, ponto(10, 10))

        titulo = self.fonteTitulo.render("Coletados", True, (255, 255, 255))
        superficie.blit(titulo, ponto(20, 16))

        for indice, tipo in enumerate(self.tiposColetaveis):
            y = 50 + indice * alturaLinha
            pygame.draw.circle(superficie, tipo.cor, ponto(30, y + 8), round(8 * escala))
            texto = f"{tipo.rotulo}: {self.inventario.contar(tipo.tipo)}"
            superficie.blit(self.fonte.render(texto, True, (255, 255, 255)), ponto(46, y))
