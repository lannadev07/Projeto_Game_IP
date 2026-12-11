import pygame
import random

from codigo.pampa import terreno_pampa   # visual em pixel art (estilo Amazônia) de cada tipo de plataforma

#Plataformas do Pampa: troncos, solo encharcado, pisos falsos, árvores caídas

#Tempos
TEMPO_TRONCO = 90        #Tronco afunda se o jogador ficar parado 1,5 s
TEMPO_ENCHARCADO = 20    #Solo encharcado começa a afundar 0,3 s depois de pisar
TEMPO_AFUNDANDO = 60     #Quanto tempo a plataforma leva afundando
VEL_AFUNDAR = 2          #Pixels por frame
TEMPO_VOLTAR = 180       #Após sumir, retorna em 3 s

class Plataforma:  #tipos de plataforma
    """
    tipo pode ser:
      "normal"     -> chão ou plataforma comum
      "tronco"     -> afunda se o jogador ficar parado em cima
      "encharcado" -> afunda pouco depois de ser pisado
      "falso"      -> parece chão, mas não segura o jogador
      "arvore"     -> árvore caída: obstáculo alto que bloqueia o caminho
    """

    def __init__(self, x, y, largura, altura, tipo="normal"):
        self.rect = pygame.Rect(x, y, largura, altura)
        self.y_inicial = y
        self.tipo = tipo
        self.estado = "parada"   # parada, afundando ou sumida
        self.timer = 0
        # a imagem em pixel art é feita uma vez só (a "semente" deixa cada uma diferente)
        self.imagem, self.folga = terreno_pampa.criar_imagem(
            tipo, largura, altura, semente=x * 7 + y)

    def solida(self):
        return self.tipo != "falso" and self.estado != "sumida"

    def resetar(self):
        self.rect.y = self.y_inicial
        self.estado = "parada"
        self.timer = 0

    def atualizar(self, pisando, parado, jogador):
        """Atualiza a plataforma. Devolve quantos pixels ela desceu neste frame."""
        descida = 0

        if self.estado == "parada":
            if self.tipo == "tronco":
                #Só conta tempo se o jogador estiver em cima parado
                if pisando and parado:
                    self.timer += 1
                else:
                    self.timer = max(0, self.timer - 1)
                if self.timer >= TEMPO_TRONCO:
                    self.estado = "afundando"
                    self.timer = 0

            elif self.tipo == "encharcado":
                #Depois de pisar, afunda mesmo que o jogador saia
                if pisando or self.timer > 0:
                    self.timer += 1
                if self.timer >= TEMPO_ENCHARCADO:
                    self.estado = "afundando"
                    self.timer = 0

        elif self.estado == "afundando":
            self.rect.y += VEL_AFUNDAR
            descida = VEL_AFUNDAR
            self.timer += 1
            if self.timer >= TEMPO_AFUNDANDO:
                self.estado = "sumida"
                self.timer = 0

        elif self.estado == "sumida":
            self.timer += 1
            if self.timer >= TEMPO_VOLTAR:
                lugar_original = pygame.Rect(
                    self.rect.x, self.y_inicial, self.rect.width, self.rect.height
                )
                #Só volta se o jogador não estiver no lugar
                if not jogador.colliderect(lugar_original):
                    self.resetar()

        return descida

    def desenhar(self, tela, camera_x):
        if self.estado == "sumida":
            return

        x = self.rect.x - camera_x
        if x + self.rect.width < 0 or x > tela.get_width():
            return                                   # fora da tela, nem desenha
        y = self.rect.y

        if self.tipo == "tronco" and self.estado == "parada" and self.timer > 0:
            y += random.randint(-1, 1)               #Treme um pouco quando o jogador fica parado nele

        tela.blit(self.imagem, (x, y - self.folga))


def criar_fase():
    """Devolve a lista de plataformas da fase (x, y, largura, altura, tipo)."""
    return [
        #Chão para treino
        Plataforma(0, 400, 900, 50),
        Plataforma(400, 320, 150, 20),
        Plataforma(700, 250, 150, 20),

        #Buraco com troncos que podem afundar
        Plataforma(930, 400, 70, 18, "tronco"),
        Plataforma(1030, 400, 70, 18, "tronco"),

        #Obstáculos de árvores
        Plataforma(1100, 400, 600, 50),
        Plataforma(1230, 320, 100, 20),              #Passar por cima
        Plataforma(1340, 320, 50, 20, "falso"),      #Piso falso: engana o jogador
        Plataforma(1400, 230, 60, 170, "arvore"),

        #Solo encharcado
        Plataforma(1735, 380, 60, 20, "encharcado"),
        Plataforma(1815, 380, 60, 20, "encharcado"),

        #Chão, depois buraco com 3 troncos
        Plataforma(1900, 400, 500, 50),
        Plataforma(2020, 320, 120, 20),
        Plataforma(2430, 400, 70, 18, "tronco"),
        Plataforma(2530, 400, 70, 18, "tronco"),
        Plataforma(2630, 400, 70, 18, "tronco"),

        #Mais um obstáculo de árvore
        Plataforma(2700, 400, 300, 50),
        Plataforma(2730, 320, 90, 20),
        Plataforma(2850, 230, 60, 170, "arvore"),
    ]