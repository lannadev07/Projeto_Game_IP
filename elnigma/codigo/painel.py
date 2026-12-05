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

        for indice, tipo in enumerate(self.tiposColetaveis):
            y = 50 + indice * 32
            quantidade = self.inventario.contar(tipo.tipo)

            slotRect = pygame.Rect(
                deslocamentoX + round(20 * escala),
                deslocamentoY + round((y - 2) * escala),
                round(26 * escala),
                round(26 * escala),
            )
            pygame.draw.rect(superficie, (42, 34, 30), slotRect)
            pygame.draw.rect(superficie, (92, 62, 40), slotRect, max(1, round(escala)))

            superficie.blit(self._iconesEscalados[tipo], ponto(22, y))

            nome = self.fonte.render(tipo.rotulo, True, (242, 236, 220))
            superficie.blit(nome, ponto(54, y + 4))

            corQtd = (140, 232, 102) if quantidade > 0 else (180, 174, 164)
            textoQtd = self.fonteContagem.render(f"x{quantidade}", True, corQtd)
            posX = deslocamentoX + round(170 * escala) - textoQtd.get_width()
            posY = deslocamentoY + round((y + 3) * escala)
            superficie.blit(textoQtd, (posX, posY))

        if jogador is not None:
            self._desenharBarras(superficie, escala, deslocamento, jogador)

    def _desenharBarras(self, superficie, escala, deslocamento, jogador):
        """Desenha as barras de Vida e Energia (com aviso de fadiga) no canto superior direito."""
        deslocamentoX, deslocamentoY = deslocamento
        baseX = 720
        baseY = 10
        superficie.blit(self._painelStatus, (deslocamentoX + round(baseX * escala), deslocamentoY + round(baseY * escala)))

        self._desenharBarra(
            superficie, escala, deslocamento,
            x=baseX + 14, y=baseY + 14, largura=134, altura=15,
            atual=jogador.vida, maximo=jogador.vidaMax,
            rotulo="VIDA", cor=(224, 46, 54), corBrilho=(255, 118, 122),
        )

        if jogador.fadiga:
            corEnergia, corBrilhoE, textoEnergia = (235, 120, 30), (255, 190, 90), "FADIGA!"
        elif jogador.energia < 30:
            corEnergia, corBrilhoE, textoEnergia = (240, 190, 40), (255, 232, 120), "ENERGIA"
        else:
            corEnergia, corBrilhoE, textoEnergia = (47, 184, 92), (140, 232, 110), "ENERGIA"

        self._desenharBarra(
            superficie, escala, deslocamento,
            x=baseX + 14, y=baseY + 44, largura=134, altura=15,
            atual=jogador.energia, maximo=jogador.energiaMax,
            rotulo=textoEnergia, cor=corEnergia, corBrilho=corBrilhoE,
        )

    def _desenharBarra(self, superficie, escala, deslocamento, x, y, largura, altura, atual, maximo, rotulo, cor, corBrilho):
        deslocamentoX, deslocamentoY = deslocamento
        texto = self.fonte.render(rotulo, True, (255, 180, 90) if rotulo == "FADIGA!" else (242, 236, 220))
        superficie.blit(texto, (deslocamentoX + round(x * escala), deslocamentoY + round((y - 1) * escala)))

        bx = deslocamentoX + round((x + 68) * escala)
        by = deslocamentoY + round(y * escala)
        bw = round(largura * escala)
        bh = round(altura * escala)

        pygame.draw.rect(superficie, (18, 12, 10), (bx - 2, by - 2, bw + 4, bh + 4))
        pygame.draw.rect(superficie, (48, 38, 34), (bx, by, bw, bh))

        proporcao = max(0.0, min(1.0, atual / max(1.0, maximo)))
        preenchido = round(bw * proporcao)
        if preenchido > 0:
            pygame.draw.rect(superficie, cor, (bx, by, preenchido, bh))
            pygame.draw.rect(superficie, corBrilho, (bx, by, preenchido, max(2, bh // 3)))

        valor = self.fonte.render(f"{int(round(atual))}", True, (255, 255, 255))
        superficie.blit(valor, (bx + (bw - valor.get_width()) // 2, by + (bh - valor.get_height()) // 2))
