import pygame

from codigo.configuracoes import larguraTela

SENHA_DEV = "sistemadev"

FASES_DEV = (
    (1, "1 - Caatinga"),
    (2, "2 - Pampa"),
    (3, "3 - Amazônia"),
)


class MenuDev:
    """Atalho de menu no canto superior direito durante as fases (Tutorial,
    Voltar ao Menu e Área de Desenvolvedor)."""

    def __init__(self):
        self.aberto = False
        self.modo = "atalhos"  # "atalhos" ou "dev"
        self.autenticado = False
        self.senhaDigitada = ""
        self.erro = False

        # Coordenadas no espaço lógico do jogo (960x540)
        self.rectBotao = pygame.Rect(larguraTela - 96, 10, 86, 28)
        self.rectPainelAtalhos = pygame.Rect(larguraTela - 220, 44, 210, 128)
        self.rectBotaoTutorial = pygame.Rect(larguraTela - 206, 56, 182, 30)
        self.rectBotaoVoltarMenu = pygame.Rect(larguraTela - 206, 93, 182, 30)
        self.rectBotaoDev = pygame.Rect(larguraTela - 206, 130, 182, 30)

        self.rectPainelSenha = pygame.Rect(larguraTela - 230, 44, 220, 128)
        self.rectCampoSenha = pygame.Rect(larguraTela - 216, 74, 192, 28)
        self.rectBotaoEntrar = pygame.Rect(larguraTela - 216, 110, 192, 28)

        self.rectPainelFases = pygame.Rect(larguraTela - 264, 44, 254, 190)
        self.botoesFases = [
            (
                numero,
                rotulo,
                pygame.Rect(larguraTela - 250, 74 + indice * 38, 166, 30),
                pygame.Rect(larguraTela - 78, 74 + indice * 38, 54, 30),
            )
            for indice, (numero, rotulo) in enumerate(FASES_DEV)
        ]
        self.rectBotaoBoss = pygame.Rect(larguraTela - 250, 74 + 3 * 38, 226, 30)

        self._escalaCache = None
        self._fonteTitulo = None
        self._fonteNormal = None
        self._fontePequena = None

    def _refazerCache(self, escala):
        if escala == self._escalaCache:
            return
        self._escalaCache = escala
        self._fonteTitulo = pygame.font.SysFont("Arial", max(11, round(15 * escala)), bold=True)
        self._fonteNormal = pygame.font.SysFont("Arial", max(10, round(14 * escala)))
        self._fontePequena = pygame.font.SysFont("Arial", max(9, round(12 * escala)))

    @staticmethod
    def _paraCoordenadasDoJogo(posicao, escala, deslocamento):
        return ((posicao[0] - deslocamento[0]) / escala, (posicao[1] - deslocamento[1]) / escala)

    def _validarSenha(self):
        if self.senhaDigitada == SENHA_DEV:
            self.autenticado = True
            self.erro = False
            self.senhaDigitada = ""
        else:
            self.erro = True
            self.senhaDigitada = ""

    def tratarEvento(self, evento, escala, deslocamento):
        """Processa eventos do mini menu.
        Retorna:
        - ('fase', numero) quando uma fase é escolhida (1=Caatinga, 2=Pampa, 3=Amazônia)
        - 'consumido' quando o evento pertence ao mini menu
        - None quando o evento não foi tratado pelo mini menu
        """
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            x, y = self._paraCoordenadasDoJogo(evento.pos, escala, deslocamento)
            if self.rectBotao.collidepoint(x, y):
                self.aberto = not self.aberto
                self.modo = "atalhos"
                self.erro = False
                return "consumido"

            if not self.aberto:
                return None

            if self.modo == "atalhos":
                if self.rectBotaoTutorial.collidepoint(x, y):
                    self.aberto = False
                    return "tutorial"
                if self.rectBotaoVoltarMenu.collidepoint(x, y):
                    self.aberto = False
                    return "voltar_menu"
                if self.rectBotaoDev.collidepoint(x, y):
                    self.modo = "dev"
                    self.erro = False
                    return "consumido"
                if self.rectPainelAtalhos.collidepoint(x, y):
                    return "consumido"
                self.aberto = False
                return "consumido"

            if self.modo == "atalhos":
                return "consumido"

            if not self.autenticado:
                if self.rectBotaoEntrar.collidepoint(x, y):
                    self._validarSenha()
                    return "consumido"
                if self.rectPainelSenha.collidepoint(x, y):
                    return "consumido"
                self.aberto = False
                self.erro = False
                return "consumido"

            for numero, _, rect, rectFim in self.botoesFases:
                if rect.collidepoint(x, y):
                    self.aberto = False
                    return ("fase", numero, False)
                if rectFim.collidepoint(x, y):
                    self.aberto = False
                    return ("fase", numero, True)
            if self.rectBotaoBoss.collidepoint(x, y):
                self.aberto = False
                return "boss_vitoria"
            if self.rectPainelFases.collidepoint(x, y):
                return "consumido"
            self.aberto = False
            return "consumido"

        if evento.type == pygame.KEYDOWN and self.aberto:
            if evento.key == pygame.K_ESCAPE:
                self.aberto = False
                self.erro = False
                return "consumido"

            if self.modo == "atalhos":
                return "consumido"

            if not self.autenticado:
                if evento.key == pygame.K_BACKSPACE:
                    self.senhaDigitada = self.senhaDigitada[:-1]
                    self.erro = False
                elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self._validarSenha()
                elif evento.unicode and evento.unicode.isprintable() and len(self.senhaDigitada) < 24:
                    self.senhaDigitada += evento.unicode
                    self.erro = False
                return "consumido"

            irParaFim = bool(pygame.key.get_mods() & pygame.KMOD_SHIFT)
            if evento.key in (pygame.K_1, pygame.K_KP1):
                self.aberto = False
                return ("fase", 1, irParaFim)
            if evento.key in (pygame.K_2, pygame.K_KP2):
                self.aberto = False
                return ("fase", 2, irParaFim)
            if evento.key in (pygame.K_3, pygame.K_KP3):
                self.aberto = False
                return ("fase", 3, irParaFim)
            return "consumido"

        return None

    def desenhar(self, superficie, escala=1.0, deslocamento=(0, 0)):
        self._refazerCache(escala)
        deslocamentoX, deslocamentoY = deslocamento

        def ret(r):
            return pygame.Rect(
                deslocamentoX + round(r.x * escala),
                deslocamentoY + round(r.y * escala),
                round(r.w * escala),
                round(r.h * escala),
            )

        mouse = self._paraCoordenadasDoJogo(pygame.mouse.get_pos(), escala, deslocamento)
        hoverBotao = self.rectBotao.collidepoint(mouse)

        # Botão compacto no canto superior direito
        botaoPx = ret(self.rectBotao)
        corFundoBotao = (58, 38, 22) if (hoverBotao or self.aberto) else (32, 22, 16)
        corBordaBotao = (255, 220, 90) if (hoverBotao or self.aberto) else (156, 102, 56)
        pygame.draw.rect(superficie, corFundoBotao, botaoPx, border_radius=max(3, round(6 * escala)))
        pygame.draw.rect(superficie, corBordaBotao, botaoPx, width=max(1, round(2 * escala)),
                         border_radius=max(3, round(6 * escala)))

        rotuloBotao = "MENU"
        textoBotao = self._fonteTitulo.render(rotuloBotao, True, (255, 235, 160))
        rectTexto = textoBotao.get_rect(center=(botaoPx.centerx - round(7 * escala), botaoPx.centery))
        superficie.blit(textoBotao, rectTexto)

        # Pequena seta indicando abrir/fechar
        cx = botaoPx.right - round(14 * escala)
        cy = botaoPx.centery
        tam = max(3, round(4 * escala))
        if self.aberto:
            pontos = [(cx - tam, cy + tam // 2), (cx + tam, cy + tam // 2), (cx, cy - tam // 2)]
        else:
            pontos = [(cx - tam, cy - tam // 2), (cx + tam, cy - tam // 2), (cx, cy + tam // 2)]
        pygame.draw.polygon(superficie, (255, 220, 90), pontos)

        if not self.aberto:
            return

        if self.modo == "atalhos":
            self._desenharPainelAtalhos(superficie, escala, ret, mouse)
        elif not self.autenticado:
            self._desenharPainelSenha(superficie, escala, ret, mouse)
        else:
            self._desenharPainelFases(superficie, escala, ret, mouse)

    def _desenharPainelAtalhos(self, superficie, escala, ret, mouse):
        painelPx = ret(self.rectPainelAtalhos)
        self._desenharPainelBase(superficie, escala, painelPx)

        opcoes = (
            (self.rectBotaoTutorial, "Tutorial", (44, 86, 136), (68, 122, 186), (125, 185, 225)),
            (self.rectBotaoVoltarMenu, "Voltar ao Menu", (132, 74, 38), (168, 96, 48), (195, 136, 72)),
            (self.rectBotaoDev, "Área Dev", (58, 86, 42), (85, 130, 58), (130, 185, 95)),
        )
        for rect, rotulo, corBase, corHover, corBordaBase in opcoes:
            btnPx = ret(rect)
            hover = rect.collidepoint(mouse)
            corFundo = corHover if hover else corBase
            corBorda = (255, 220, 90) if hover else corBordaBase
            pygame.draw.rect(superficie, corFundo, btnPx, border_radius=max(2, round(5 * escala)))
            pygame.draw.rect(superficie, corBorda, btnPx, width=max(1, round(1 * escala)),
                             border_radius=max(2, round(5 * escala)))
            texto = self._fonteTitulo.render(rotulo, True, (255, 255, 255))
            superficie.blit(texto, texto.get_rect(center=btnPx.center))

    def _desenharPainelBase(self, superficie, escala, rectPx):
        fundo = pygame.Surface((rectPx.w, rectPx.h), pygame.SRCALPHA)
        fundo.fill((24, 15, 10, 235))
        superficie.blit(fundo, rectPx.topleft)
        pygame.draw.rect(superficie, (156, 102, 56), rectPx, width=max(1, round(2 * escala)),
                         border_radius=max(4, round(8 * escala)))

    def _desenharPainelSenha(self, superficie, escala, ret, mouse):
        painelBase = pygame.Rect(self.rectPainelSenha)
        if self.erro:
            painelBase.h += 18
        painelPx = ret(painelBase)
        self._desenharPainelBase(superficie, escala, painelPx)

        titulo = self._fonteTitulo.render("Acesso Dev (Senha)", True, (255, 220, 120))
        superficie.blit(titulo, (painelPx.x + round(14 * escala), painelPx.y + round(10 * escala)))

        campoPx = ret(self.rectCampoSenha)
        pygame.draw.rect(superficie, (18, 14, 12), campoPx, border_radius=max(2, round(4 * escala)))
        corBordaCampo = (230, 85, 85) if self.erro else (120, 180, 90)
        pygame.draw.rect(superficie, corBordaCampo, campoPx, width=max(1, round(2 * escala)),
                         border_radius=max(2, round(4 * escala)))

        if self.senhaDigitada:
            mascara = "*" * len(self.senhaDigitada)
            if (pygame.time.get_ticks() // 500) % 2 == 0:
                mascara += "|"
            textoCampo = self._fonteNormal.render(mascara, True, (255, 255, 255))
        else:
            cursor = "|" if (pygame.time.get_ticks() // 500) % 2 == 0 else ""
            textoCampo = self._fonteNormal.render(f"Digite a senha{cursor}", True, (150, 140, 130))
        superficie.blit(textoCampo, (campoPx.x + round(8 * escala),
                                     campoPx.centery - textoCampo.get_height() // 2))

        entrarPx = ret(self.rectBotaoEntrar)
        hoverEntrar = self.rectBotaoEntrar.collidepoint(mouse)
        corEntrar = (75, 150, 60) if hoverEntrar else (50, 110, 42)
        pygame.draw.rect(superficie, corEntrar, entrarPx, border_radius=max(2, round(4 * escala)))
        pygame.draw.rect(superficie, (150, 220, 100), entrarPx, width=max(1, round(1 * escala)),
                         border_radius=max(2, round(4 * escala)))
        textoEntrar = self._fonteTitulo.render("Entrar", True, (255, 255, 255))
        superficie.blit(textoEntrar, textoEntrar.get_rect(center=entrarPx.center))

        if self.erro:
            textoErro = self._fontePequena.render("Senha incorreta!", True, (245, 95, 95))
            superficie.blit(textoErro, (painelPx.x + round(14 * escala), entrarPx.bottom + round(6 * escala)))

    def _desenharPainelFases(self, superficie, escala, ret, mouse):
        painelPx = ret(self.rectPainelFases)
        self._desenharPainelBase(superficie, escala, painelPx)

        titulo = self._fonteTitulo.render("Pular para Fase", True, (255, 220, 120))
        superficie.blit(titulo, (painelPx.x + round(14 * escala), painelPx.y + round(10 * escala)))

        for _, rotulo, rect, rectFim in self.botoesFases:
            btnPx = ret(rect)
            hover = rect.collidepoint(mouse)
            corFundo = (85, 130, 58) if hover else (52, 76, 40)
            corBorda = (255, 220, 90) if hover else (130, 185, 95)
            pygame.draw.rect(superficie, corFundo, btnPx, border_radius=max(2, round(5 * escala)))
            pygame.draw.rect(superficie, corBorda, btnPx, width=max(1, round(1 * escala)),
                             border_radius=max(2, round(5 * escala)))
            texto = self._fonteNormal.render(rotulo, True, (255, 255, 255))
            superficie.blit(texto, (btnPx.x + round(10 * escala), btnPx.centery - texto.get_height() // 2))

            fimPx = ret(rectFim)
            hoverFim = rectFim.collidepoint(mouse)
            corFundoFim = (145, 96, 42) if hoverFim else (92, 60, 28)
            corBordaFim = (255, 220, 90) if hoverFim else (190, 140, 75)
            pygame.draw.rect(superficie, corFundoFim, fimPx, border_radius=max(2, round(5 * escala)))
            pygame.draw.rect(superficie, corBordaFim, fimPx, width=max(1, round(1 * escala)),
                             border_radius=max(2, round(5 * escala)))
            textoFim = self._fonteNormal.render("Fim", True, (255, 240, 195))
            superficie.blit(textoFim, textoFim.get_rect(center=fimPx.center))

        bossPx = ret(self.rectBotaoBoss)
        hoverBoss = self.rectBotaoBoss.collidepoint(mouse)
        corFundoBoss = (158, 114, 34) if hoverBoss else (108, 76, 24)
        corBordaBoss = (255, 220, 90) if hoverBoss else (218, 174, 72)
        pygame.draw.rect(superficie, corFundoBoss, bossPx, border_radius=max(2, round(5 * escala)))
        pygame.draw.rect(superficie, corBordaBoss, bossPx, width=max(1, round(1 * escala)),
                         border_radius=max(2, round(5 * escala)))
        textoBoss = self._fonteNormal.render("Boss (Sucesso Tupã-Açu)", True, (255, 245, 200))
        superficie.blit(textoBoss, textoBoss.get_rect(center=bossPx.center))
