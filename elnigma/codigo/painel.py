import pygame


class Painel:
    """HUD estilizado com ícones pixel art dos coletáveis e barras de Vida e Energia."""

    def __init__(self, inventario, tiposColetaveis):
        self.inventario = inventario
        self.tiposColetaveis = tiposColetaveis
        self._escala = None
        self.fonte = None
        self.fonteContagem = None
        self.fonteTitulo = None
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

    def desenhar(self, superficie, escala=1.0, deslocamento=(0, 0), jogador=None):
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
