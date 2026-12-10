import math
import os
import random
import pygame

#Caminhos baseados na localização deste arquivo (elnigma/codigo/coletaveis.py)
PASTA = os.path.dirname(os.path.abspath(__file__))  # elnigma/codigo
RAIZ = os.path.dirname(PASTA)                       # elnigma
PASTA_RECURSOS = os.path.join(RAIZ, "recursos")     # elnigma/recursos

#Sons
PASTA_SONS = os.path.join(PASTA_RECURSOS, "sons")
SOM_COLETA = os.path.join(PASTA_SONS, "coletar_brilho.wav")
VOLUME_COLETA = 0.6

#Imagens
caminhoGarrafaCaatinga = os.path.join(
    PASTA_RECURSOS, "coletaveis_img", "agua_caatinga.png"
)


def _desenharGradePixelArt(grade, paleta, tamanhoFinal=28):
    """Constrói um sprite pixel art a partir de uma matriz de caracteres."""
    altura = len(grade)
    largura = len(grade[0])
    base = pygame.Surface((largura, altura), pygame.SRCALPHA)
    for y, linha in enumerate(grade):
        for x, ch in enumerate(linha):
            if ch != ".":
                base.set_at((x, y), paleta[ch])
    return pygame.transform.scale(base, (tamanhoFinal, tamanhoFinal))


class Particula(pygame.sprite.Sprite):
    """Bolinha que sai do item quando ele é coletado."""

    def __init__(self, centro, cor):
        super().__init__()
        self.pos = pygame.Vector2(centro)
        angulo = random.uniform(0, math.tau)
        velocidade = random.uniform(60, 160)
        self.vel = pygame.Vector2(math.cos(angulo), math.sin(angulo)) * velocidade
        self.cor = cor
        self.duracao = random.uniform(0.35, 0.6)
        self.tempo = 0.0
        self.raio = random.randint(2, 4)
        self.imagem = pygame.Surface((self.raio * 2, self.raio * 2), pygame.SRCALPHA)
        self.rect = self.imagem.get_rect(center=self.pos)

    def update(self, dt=1 / 60):
        self.tempo += dt
        if self.tempo >= self.duracao:
            self.kill()
            return
        self.pos += self.vel * dt
        self.vel *= 0.92
        alfa = max(0, int(255 * (1 - self.tempo / self.duracao)))
        self.imagem.fill((0, 0, 0, 0))
        pygame.draw.circle(self.imagem, (*self.cor, alfa), (self.raio, self.raio), self.raio)
        self.rect.center = self.pos


class TextoFlutuante(pygame.sprite.Sprite):
    """Texto que sobe e some (ex.: '+ Água')."""

    _fonte = None

    def __init__(self, centro, texto, cor):
        super().__init__()
        if TextoFlutuante._fonte is None:
            TextoFlutuante._fonte = pygame.font.Font(None, 24)
        self.base = TextoFlutuante._fonte.render(texto, True, cor)
        self.imagem = self.base.copy()
        self.pos = pygame.Vector2(centro)
        self.rect = self.imagem.get_rect(center=self.pos)
        self.duracao = 0.9
        self.tempo = 0.0

    def update(self, dt=1 / 60):
        self.tempo += dt
        if self.tempo >= self.duracao:
            self.kill()
            return
        self.pos.y -= 40 * dt
        self.imagem = self.base.copy()
        self.imagem.set_alpha(max(0, int(255 * (1 - self.tempo / self.duracao))))
        self.rect.center = self.pos


class Coletavel(pygame.sprite.Sprite):
    """Classe mãe dos itens coletáveis."""

    tipo = "item"
    rotulo = "Item"
    cor = (255, 255, 255)
    DURACAO_COLETA = 0.35

    _somColeta = None
    _somCarregado = False

    def __init__(self, x, y, tamanho=(32, 32)):
        super().__init__()
        self.imagemBase = self._criarImagem()
        self.imagem = self.imagemBase
        self.rect = self.imagem.get_rect(center=(x, y))
        self.yInicial = float(self.rect.y)
        self.coletado = False
        self.tempoColeta = 0.0

    def _criarImagem(self):
        superficie = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.circle(superficie, self.cor, (12, 12), 11)
        return superficie

    @staticmethod
    def _carregarSom():
        if Coletavel._somCarregado:
            return Coletavel._somColeta

        Coletavel._somCarregado = True
        caminho = SOM_COLETA
        try:
            som = pygame.mixer.Sound(caminho)
            som.set_volume(VOLUME_COLETA)
            Coletavel._somColeta = som
        except (pygame.error, FileNotFoundError):
            print(f"[aviso] Som não encontrado: {caminho}")
        return Coletavel._somColeta

    def _tocarSom(self):
        som = self._carregarSom()
        if som:
            som.play()

    def _criarEfeitos(self, grupoEfeitos):
        if grupoEfeitos is None:
            return
        for _ in range(10):
            grupoEfeitos.add(Particula(self.rect.center, self.cor))
        grupoEfeitos.add(
            TextoFlutuante((self.rect.centerx, self.rect.top), f"+ {self.rotulo}", self.cor)
        )

    def aplicar(self, jogador, grupoEfeitos=None):
        """Quando pega o item: soma no inventário, toca som e dispara partículas."""
        if self.coletado:
            return False
        self.coletado = True
        self.tempoColeta = 0.0
        self._tocarSom()
        self._criarEfeitos(grupoEfeitos)

        jogador.inventario.adicionar(self.tipo)
        jogador.energia = min(jogador.energiaMax, jogador.energia + 30.0)
        if jogador.energia >= 15.0:
            jogador.fadiga = False
        return True

    def update(self, dt=1 / 60):
        if not self.coletado:
            return
        self.tempoColeta += dt
        progresso = min(self.tempoColeta / self.DURACAO_COLETA, 1.0)
        if progresso >= 1.0:
            self.kill()
            return

        escala = 1.0 - 0.5 * progresso
        w = max(1, int(self.imagemBase.get_width() * escala))
        h = max(1, int(self.imagemBase.get_height() * escala))
        self.imagem = pygame.transform.scale(self.imagemBase, (w, h))
        self.imagem.set_alpha(max(0, int(255 * (1 - progresso))))

        centroX = self.rect.centerx
        centroY = self.yInicial + self.imagemBase.get_height() / 2 - 25 * progresso
        self.rect = self.imagem.get_rect(center=(centroX, centroY))


class Agua(Coletavel):
    tipo = "agua"
    nome = "Água"
    arquivo_imagem = "agua.png"
    cor = (60, 140, 255)
    quantidade = 30

    def apply(self, jogador):
        jogador.hydration = min(jogador.hydration + self.quantidade, jogador.max_hydration)
    rotulo = "Água"
    cor = (60, 175, 255)

    def _criarImagem(self):
        grade = [
            "......OOOO......",
            ".....OmmmmO.....",
            "......OOOO......",
            ".....OcCCcO.....",
            "...OOcCCCCcOO...",
            "..OcCWWcCCbSSO..",
            ".OcCWwwcCCbSssO.",
            ".OcCccSSbbbsbbO.",
            ".OcbSSssSbbbbbO.",
            ".OcbbSssSbbbbbO.",
            ".OcbbbbbbSssbbO.",
            "..OcbbbbbbSSbO..",
            "...ObbbbbbbbO...",
            "....OOddddOO....",
            "......OOOO......",
            "................",
        ]
        paleta = {
            "O": (18, 30, 44),
            "m": (162, 168, 178),
            "c": (52, 168, 212),
            "C": (98, 214, 238),
            "b": (34, 126, 186),
            "d": (20, 82, 132),
            "W": (228, 252, 255),
            "w": (165, 240, 248),
            "S": (118, 72, 36),
            "s": (168, 112, 62),
        }
        return _desenharGradePixelArt(grade, paleta, 28)


class AguaCaatinga(Agua):
    """Garrafa de água exclusiva da fase da Caatinga."""

    def _criarImagem(self):
        imagem = pygame.image.load(caminhoGarrafaCaatinga).convert_alpha()
        return pygame.transform.scale(imagem, (32, 32))


class Alimento(Coletavel):
    tipo = "alimento"
    nome = "Alimento"
    arquivo_imagem = "alimento.png"
    cor = (220, 60, 60)
    quantidade = 25

    def apply(self, jogador):
        jogador.energy = min(jogador.energy + self.quantidade, jogador.max_energy)

    rotulo = "Açaí"
    cor = (180, 90, 255)

    def aplicar(self, jogador, grupoEfeitos=None):
        if self.coletado:
            return False
        self.coletado = True
        self.tempoColeta = 0.0
        self._tocarSom()
        self._criarEfeitos(grupoEfeitos)

        jogador.inventario.adicionar(self.tipo)
        jogador.energia = min(jogador.energiaMax, jogador.energia + 25.0)
        jogador.vida = min(jogador.vidaMax, jogador.vida + 15.0)
        if jogador.energia >= 15.0:
            jogador.fadiga = False
        return True

    def _criarImagem(self):
        grade = [
            "......OOO.......",
            ".....OgGGO..OO..",
            "....OggGO..OlpO.",
            "....OOOOOOOlppO.",
            "..OOplllpPppppO.",
            ".OplWWlppppdppO.",
            ".OplllpppdppppO.",
            "OmmmmmmmmmmmmmmO",
            "OmMMMMMMMMMMMMmO",
            ".OmmmmmmmmmmmmO.",
            ".OmmddddddddmmO.",
            "..OmmmddddmmmO..",
            "...OOmmmmmmOO...",
            ".....OOOOOO.....",
            "................",
            "................",
        ]
        paleta = {
            "O": (34, 16, 38),
            "g": (34, 132, 62),
            "G": (110, 214, 92),
            "p": (112, 34, 168),
            "P": (148, 60, 212),
            "l": (176, 98, 236),
            "W": (236, 198, 255),
            "m": (142, 78, 42),
            "M": (182, 112, 68),
            "d": (88, 44, 24),
        }
        return _desenharGradePixelArt(grade, paleta, 28)


class KitPrimeirosSocorros(Coletavel):
    tipo = "kit"
    rotulo = "Kit"
    cor = (80, 225, 110)

    def aplicar(self, jogador, grupoEfeitos=None):
        if self.coletado or jogador.vida >= jogador.vidaMax:
            return False
        self.coletado = True
        self.tempoColeta = 0.0
        self._tocarSom()
        self._criarEfeitos(grupoEfeitos)

        jogador.inventario.adicionar(self.tipo)
        jogador.vida = min(jogador.vidaMax, jogador.vida + 35.0)
        return True

    def _criarImagem(self):
        grade = [
            ".....OOOOOO.....",
            "....OhhhhhhO....",
            ".OOoOooooooOoOO.",
            "OwwwwwwwwwwwwwwO",
            "OwWWWWrrrrWWWWwO",
            "OwWWWWrrrrWWWWwO",
            "OwWWrrrrrrrrWWwO",
            "OwWWrrrrrrrrWWwO",
            "OwWWWWrrrrWWWWwO",
            "OwWWWWrrrrWWWWwO",
            "OmmmmmmmmmmmmmmO",
            "OsssssOOOOsssssO",
            "OssssssssssssssO",
            ".OOOOOOOOOOOOOO.",
            "................",
            "................",
        ]
        paleta = {
            "O": (30, 24, 26),
            "h": (110, 92, 84),
            "o": (168, 174, 184),
            "w": (222, 228, 236),
            "W": (248, 250, 252),
            "r": (224, 46, 54),
            "m": (184, 192, 204),
            "s": (152, 160, 174),
        }
        return _desenharGradePixelArt(grade, paleta, 28)


# Mapa de tipo -> classe (usado pelo Inventario para aplicar o efeito)
EFEITOS = {
    "agua": Agua,
    "alimento": Alimento,
    "kit": KitPrimeirosSocorros,
}

# ordem que aparece no painel
tiposColetaveis = (Agua, Alimento, KitPrimeirosSocorros)