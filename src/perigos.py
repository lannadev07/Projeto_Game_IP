import math
import os
import pygame

# Pasta raiz do projeto (um nível acima de src/)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_IMAGENS = os.path.join(BASE_DIR, "assets", "images")


class Perigo(pygame.sprite.Sprite):
    """Classe base (Hazard) para todos os perigos e fenômenos climáticos."""

    tipo = "base"
    nome = "Perigo"
    arquivo_imagem = None
    cor = (255, 80, 80)
    solido = False  # True para obstáculos que funcionam como plataforma/parede

    _cache_imagens = {}

    def __init__(self, x, y, largura=32, altura=32):
        super().__init__()
        self.image = self._carregar_imagem((largura, altura))
        self.rect = self.image.get_rect(topleft=(x, y))

    @classmethod
    def _carregar_imagem(cls, tamanho):
        chave = (cls.arquivo_imagem, tamanho)
        if chave in cls._cache_imagens:
            return cls._cache_imagens[chave]

        imagem = None
        if cls.arquivo_imagem:
            caminho = os.path.join(PASTA_IMAGENS, cls.arquivo_imagem)
            try:
                imagem = pygame.image.load(caminho).convert_alpha()
                imagem = pygame.transform.scale(imagem, tamanho)
            except (pygame.error, FileNotFoundError):
                pass  # Usa placeholder colorido se a imagem ainda não existir

        if imagem is None:
            imagem = pygame.Surface(tamanho, pygame.SRCALPHA)
            imagem.fill(cls.cor)

        cls._cache_imagens[chave] = imagem
        return imagem

    def update(self, dt=1 / 60):
        """Atualiza o comportamento do perigo a cada frame."""
        pass

    def afetar(self, jogador, dt=1 / 60):
        """Efeito aplicado ao jogador ao encostar no perigo."""
        raise NotImplementedError("Subclasses devem implementar afetar(jogador, dt)")

    # Alias em inglês para manter compatibilidade com o diagrama UML do roteiro
    affect = afetar


class Fogo(Perigo):
    """Queimadas (Cerrado e Amazônia): focos de fogo que avançam e bloqueiam rotas."""

    tipo = "fogo"
    nome = "Queimada"
    arquivo_imagem = "fogo.png"
    cor = (255, 85, 20)

    def __init__(self, x, y, largura=32, altura=32, alcance_x=120, velocidade=70):
        super().__init__(x, y, largura, altura)
        self.x_inicial = x
        self.alcance_x = alcance_x
        self.velocidade = velocidade
        self.direcao = 1
        self.dano_por_segundo = 25.0

    def update(self, dt=1 / 60):
        if self.alcance_x > 0:
            self.rect.x += int(self.velocidade * self.direcao * dt)
            if self.rect.x >= self.x_inicial + self.alcance_x:
                self.rect.x = self.x_inicial + self.alcance_x
                self.direcao = -1
            elif self.rect.x <= self.x_inicial:
                self.rect.x = self.x_inicial
                self.direcao = 1

    def afetar(self, jogador, dt=1 / 60):
        jogador.health = max(0.0, jogador.health - self.dano_por_segundo * dt)


class Vento(Perigo):
    """Rajadas de vento (Caatinga e Amazônia): empurram o jogador e alteram o salto."""

    tipo = "vento"
    nome = "Rajada de Vento"
    arquivo_imagem = "vento.png"
    cor = (180, 225, 255, 110)  # Semitransparente para enxergar o personagem dentro

    def __init__(self, x, y, largura=140, altura=180, forca_x=-160, forca_y=-120):
        super().__init__(x, y, largura, altura)
        self.forca_x = forca_x  # Negativo empurra para trás; positivo empurra para frente
        self.forca_y = forca_y  # Altera a gravidade/altura do pulo na zona de vento

    def afetar(self, jogador, dt=1 / 60):
        jogador.rect.x += int(self.forca_x * dt)
        if hasattr(jogador, "vel_y") and not getattr(jogador, "no_chao", False):
            jogador.vel_y += self.forca_y * dt


class SoloRachado(Perigo):
    """Solo rachado (Caatinga e Cerrado): plataforma que desmorona após ser pisada."""

    tipo = "solo_rachado"
    nome = "Solo Rachado"
    arquivo_imagem = "solo_rachado.png"
    cor = (165, 120, 75)
    solido = True

    def __init__(self, x, y, largura=96, altura=24, atraso_queda=0.7):
        super().__init__(x, y, largura, altura)
        self.pos_inicial = (x, y)
        self.atraso_queda = atraso_queda
        self.timer_queda = atraso_queda
        self.pisado = False
        self.caindo = False
        self.timer_respawn = 4.0

    def update(self, dt=1 / 60):
        if self.pisado and not self.caindo:
            self.timer_queda -= dt
            # Efeito visual de tremor antes de desabar
            deslocamento = 2 if int(self.timer_queda * 30) % 2 == 0 else -2
            self.rect.x = self.pos_inicial[0] + deslocamento

            if self.timer_queda <= 0:
                self.caindo = True
                self.solido = False  # Deixa de sustentar o jogador

        elif self.caindo:
            self.rect.y += int(420 * dt)
            self.timer_respawn -= dt
            if self.timer_respawn <= 0:
                # Restaura a plataforma para o jogador não ficar preso na fase
                self.rect.topleft = self.pos_inicial
                self.timer_queda = self.atraso_queda
                self.timer_respawn = 4.0
                self.pisado = False
                self.caindo = False
                self.solido = True

    def afetar(self, jogador, dt=1 / 60):
        # Ativa o desmoronamento quando o jogador pisa em cima da plataforma
        if self.solido and jogador.rect.bottom <= self.rect.top + 12:
            self.pisado = True


class Enchente(Perigo):
    """Enchente (Amazônia): nível da água sobe e desce, mudando os caminhos."""

    tipo = "enchente"
    nome = "Enchente"
    arquivo_imagem = None
    cor = (35, 115, 220, 175)

    def __init__(self, x, y_fundo, largura=260, altura_min=30, altura_max=150, velocidade=1.6):
        super().__init__(x, y_fundo - altura_min, largura, altura_min)
        self.y_fundo = y_fundo
        self.largura = largura
        self.altura_min = altura_min
        self.altura_max = altura_max
        self.velocidade = velocidade
        self.tempo = 0.0
        self.dano_por_segundo = 18.0

    def update(self, dt=1 / 60):
        self.tempo += dt * self.velocidade
        # Oscila suavemente entre 0.0 e 1.0
        fator = (math.sin(self.tempo) + 1.0) / 2.0
        nova_altura = int(self.altura_min + (self.altura_max - self.altura_min) * fator)

        self.rect.height = nova_altura
        self.rect.bottom = self.y_fundo
        self.image = pygame.Surface((self.largura, nova_altura), pygame.SRCALPHA)
        self.image.fill(self.cor)

    def afetar(self, jogador, dt=1 / 60):
        jogador.health = max(0.0, jogador.health - self.dano_por_segundo * dt)


class CalorExtremo(Perigo):
    """Calor extremo (Caatinga): áreas sem sombra drenam vida e hidratação aos poucos."""

    tipo = "calor"
    nome = "Área sem Sombra"
    arquivo_imagem = None
    cor = (255, 210, 60, 55)  # Faixa de luz solar semitransparente

    def __init__(self, x, y, largura=200, altura=220):
        super().__init__(x, y, largura, altura)
        self.dano_vida = 5.0
        self.dreno_agua = 4.0

    def afetar(self, jogador, dt=1 / 60):
        jogador.health = max(0.0, jogador.health - self.dano_vida * dt)
        jogador.hydration = max(0.0, jogador.hydration - self.dreno_agua * dt)


class ArvoreCaida(Perigo):
    """Árvore caída (Cerrado e Amazônia): obstáculo sólido que bloqueia a passagem."""

    tipo = "arvore_caida"
    nome = "Árvore Caída"
    arquivo_imagem = "arvore_caida.png"
    cor = (105, 65, 35)
    solido = True

    def __init__(self, x, y, largura=48, altura=96):
        super().__init__(x, y, largura, altura)

    def afetar(self, jogador, dt=1 / 60):
        pass  # Bloqueia apenas fisicamente por ter solido = True