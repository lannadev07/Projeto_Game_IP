import pygame
from codigo import audio
from codigo.animacao import Animador, passadaPx
from codigo.configuracoes import (ancoraSprite, escalaSprite, gravidade, quadrosPorSegundo, tamanhoJogadorAgachado,
                                  tamanhoJogadorEmPe, tamanhoSprite, teclaPressionada, velocidadeAgachado,
                                  velocidadeAndar, velocidadeCorrida, velocidadeMaximaQueda, velocidadePulo)


class Jogador(pygame.sprite.Sprite):
    def __init__(self, x, y, inventario):
        super().__init__()
        self.inventario = inventario
        # precisa ser rect por causa do pygame
        self.rect = pygame.Rect(x, y, *tamanhoJogadorEmPe)
        self.posicao = pygame.math.Vector2(x, y)
        self.velocidadeX = 0.0
        self.velocidadeY = 0.0
        self.noChao = False

        self.direcao = 1           # 1 direita / -1 esquerda
        self.viradaDe = 1          # lado de onde ele tava virando
        self._fatorVirada = 1.0    # interpolação fluida entre -1 e +1 ao virar
        self.vidaMax = 100.0
        self.vida = 100.0
        self.energiaMax = 100.0
        self.energia = 100.0
        self.fadiga = False
        self.invulneravelTempo = 0.0
        self.agachado = False
        self.correndo = False
        self.olhandoCima = False
        self.olhandoBaixo = False
        self.pulou = False         # true se ta no ar por pulo (e nao caindo)
        self.pulosRestantes = 2
        self._yQueda = None
        self._plataformas = []

        self.animador = Animador()
        self.animador.definirEscala(escalaSprite)

    # teclado
    def lerTeclas(self, teclas):
        self.correndo = not teclaPressionada(teclas, "andar")   # shift pra andar
        self.olhandoCima = teclaPressionada(teclas, "olharCima")
        self.olhandoBaixo = teclaPressionada(teclas, "olharBaixo")

        if teclaPressionada(teclas, "agachar") and self.noChao:
            self._definirAgachado(True)
        elif self.agachado and not teclaPressionada(teclas, "agachar"):
            self._definirAgachado(False)   # só levanta se tiver espaço em cima

        sentido = 0
        if teclaPressionada(teclas, "esquerda"):
            sentido -= 1
        if teclaPressionada(teclas, "direita"):
            sentido += 1

        if sentido and sentido != self.direcao:
            self.viradaDe = self.direcao
            self.direcao = sentido

        if self.agachado:
            velocidade = velocidadeAgachado
        elif self.correndo:
            velocidade = velocidadeCorrida
        else:
            velocidade = velocidadeAndar
        self.velocidadeX = sentido * velocidade

    def pular(self, tecla=None):
        if self.noChao:
            if self.agachado and not self._definirAgachado(False):
                return
            self.velocidadeY = velocidadePulo
            self.noChao = False
            self.pulou = True
            self.pulosRestantes = 1
            self.energia = max(0.0, self.energia - 3.5)
            self.animador.tocar("pulando", reiniciar=True, inicio=1)
            audio.tocar("pulo")

        elif self.pulosRestantes > 0 and tecla in (pygame.K_w, pygame.K_SPACE):
            self.velocidadeY = velocidadePulo
            self.pulou = True
            self.pulosRestantes = 0
            self.energia = max(0.0, self.energia - 3.5)
            self.animador.tocar("pulando", reiniciar=True, inicio=1)
            audio.tocar("pulo")

    def sofrerDano(self, quantidade):
        if self.invulneravelTempo > 0:
            return False

        self.vida = max(0.0, self.vida - quantidade)
        self.invulneravelTempo = 0.9
        audio.tocar("dano")
        return True

    def renascer(self, x, y):
        self._definirAgachado(False, forcar=True)
        self.posicao.update(x, y)
        self.rect.topleft = (x, y)
        self.velocidadeX = 0
        self.velocidadeY = 0
        self.pulou = False
        self.pulosRestantes = 2
        self._yQueda = None
        self.vida = self.vidaMax
        self.energia = self.energiaMax
        self.fadiga = False
        self.invulneravelTempo = 0.0
        self.animador.tocar("parado", reiniciar=True)

    # agachar
    def _definirAgachado(self, valor, forcar=False):
        """muda a hitbox sem mexer na posição do pé"""
        if valor == self.agachado:
            return True
        tamanho = tamanhoJogadorAgachado if valor else tamanhoJogadorEmPe
        novoRetangulo = pygame.Rect(0, 0, *tamanho)
        novoRetangulo.midbottom = self.rect.midbottom
        if not valor and not forcar and novoRetangulo.collidelist(self._plataformas) != -1:
            return False
        self.rect = novoRetangulo
        self.posicao.update(self.rect.x, self.rect.y)
        self.agachado = valor
        return True

    # física
    def atualizar(self, plataformas, larguraFase):
        self._plataformas = plataformas
        estavaNoChao = self.noChao
        velocidadeQueda = self.velocidadeY
        xAnterior = self.rect.x
        self._moverHorizontal(plataformas, larguraFase)
        self._moverVertical(plataformas)
        if not self.noChao:
            if self.velocidadeY <= 0 or self._yQueda is None:
                self._yQueda = self.rect.bottom
        elif not estavaNoChao and self._yQueda is not None:
            distanciaQueda = self.rect.bottom - self._yQueda
            if distanciaQueda >= 150:
                danoQueda = min(20.0, 6.0 + (distanciaQueda - 150) * 0.08)
                self.sofrerDano(danoQueda)
            self._yQueda = None
        self._atualizarStatus(1.0 / quadrosPorSegundo)
        self._atualizarAnimacao(estavaNoChao, velocidadeQueda)
        # interpola suavemente a virada horizontal sem trocar bruscamente de sprite
        self._fatorVirada += (self.direcao - self._fatorVirada) * 0.55
        if abs(self.direcao - self._fatorVirada) < 0.02:
            self._fatorVirada = float(self.direcao)
        animacaoAtual = self.animador.atual
        if animacaoAtual in passadaPx:
            distancia = abs(self.rect.x - xAnterior)
            self.animador.avancar(distancia / (passadaPx[animacaoAtual] * escalaSprite))
        else:
            self.animador.atualizar(1000 / quadrosPorSegundo)

    def _atualizarStatus(self, dt):
        if self.invulneravelTempo > 0:
            self.invulneravelTempo = max(0.0, self.invulneravelTempo - dt)

        emMovimento = abs(self.velocidadeX) > 0.1
        if emMovimento:
            taxa = 7.5 if self.correndo else 3.8
            self.energia = max(0.0, self.energia - taxa * dt)
            if self.energia <= 0.0:
                self.fadiga = True
            if self.fadiga:
                self.vida = max(0.0, self.vida - 7.0 * dt)
        elif self.noChao:
            self.energia = min(self.energiaMax, self.energia + 12.0 * dt)
            if self.fadiga and self.energia >= 15.0:
                self.fadiga = False

    def _moverHorizontal(self, plataformas, larguraFase):
        self.posicao.x += self.velocidadeX
        self.rect.x = round(self.posicao.x)
        for plataforma in plataformas:
            if self.rect.colliderect(plataforma):
                if self.velocidadeX > 0:
                    self.rect.right = plataforma.left
                elif self.velocidadeX < 0:
                    self.rect.left = plataforma.right
                self.posicao.x = self.rect.x

        # limita apenas o início esquerdo do level (sem parede invisível à direita se larguraFase for None)
        if self.rect.left < 0:
            self.rect.left = 0
        if larguraFase is not None and self.rect.right > larguraFase:
            self.rect.right = larguraFase
        self.posicao.x = self.rect.x

    def _moverVertical(self, plataformas):
        self.velocidadeY = min(self.velocidadeY + gravidade, velocidadeMaximaQueda)
        self.posicao.y += self.velocidadeY
        self.rect.y = round(self.posicao.y)
        self.noChao = False
        for plataforma in plataformas:
            if self.rect.colliderect(plataforma):
                if self.velocidadeY > 0:
                    self.rect.bottom = plataforma.top
                    self.noChao = True
                    self.pulosRestantes = 2
                elif self.velocidadeY < 0:
                    self.rect.top = plataforma.bottom
                self.velocidadeY = 0
                self.posicao.y = self.rect.y

    # animação
    def _atualizarAnimacao(self, estavaNoChao, velocidadeQueda):
        animador = self.animador

        if not self.noChao:
            if self.agachado:
                self._definirAgachado(False, forcar=True)
            if self.pulou and animador.atual == "pulando":
                if animador.terminou and self.velocidadeY > 6:
                    animador.tocar("caindo")
            elif self.velocidadeY > 3 or animador.atual == "caindo":
                animador.tocar("caindo")
            return

        self.pulou = False
        aterrissou = not estavaNoChao and velocidadeQueda > 5
        if aterrissou and not self.agachado:
            animador.tocar("aterrissando", reiniciar=True)
        if animador.atual == "aterrissando" and not animador.terminou and self.velocidadeX == 0:
            return

        if self.agachado:
            if self.velocidadeX:
                animador.tocar("andandoAgachado")
            elif animador.atual == "agachando":
                if animador.terminou:
                    animador.tocar("agachadoParado")
            elif animador.atual != "agachadoParado":
                animador.tocar("agachando")
            return

        if animador.atual == "virando" and not animador.terminou:
            return

        if self.velocidadeX:
            alvo = "correndo" if self.correndo else "andando"
            if animador.atual in passadaPx and animador.atual != alvo:
                # troca andar/correr sem resetar o passo
                totalAtual = len(animador._originais[animador.atual])
                totalAlvo = len(animador._originais[alvo])
                proporcao = animador.indice / max(1, totalAtual)
                animador.tocar(alvo)
                animador.indice = int(proporcao * totalAlvo) % totalAlvo
            else:
                animador.tocar(alvo)
        elif self.olhandoCima:
            animador.tocar("olhandoParaCima")
        elif self.olhandoBaixo:
            animador.tocar("olhandoParaBaixo")
        else:
            animador.tocar("parado")

    # desenho
    def definirEscalaDesenho(self, escala):
        """redimensiona os sprites pro tamanho da tela"""
        self.animador.definirEscala(escalaSprite * escala)

    def desenhar(self, superficie, escala=1.0, deslocamento=(0, 0), cameraX=0.0, *, escalaVisual=None):
        if self.invulneravelTempo > 0 and int(self.invulneravelTempo * 14) % 2 == 1:
            return
        espelhar = self._fatorVirada < 0
        imagem = self.animador.imagem(espelhar)
        larguraAtual = imagem.get_width()
        escalaX = abs(self._fatorVirada)
        if escalaX < 0.98:
            novaLargura = max(2, round(larguraAtual * escalaX))
            imagem = pygame.transform.scale(imagem, (novaLargura, imagem.get_height()))
        escalaFinal = escalaSprite * (escala if escalaVisual is None else escalaVisual)
        ancoraX = tamanhoSprite - ancoraSprite[0] if espelhar else ancoraSprite[0]
        x = deslocamento[0] + (self.rect.centerx - cameraX) * escala - (ancoraX * escalaFinal * escalaX)
        y = deslocamento[1] + self.rect.bottom * escala - ancoraSprite[1] * escalaFinal
        superficie.blit(imagem, (round(x), round(y)))