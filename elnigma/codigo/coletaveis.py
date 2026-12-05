import os
import math
import random
import pygame

# Pasta raiz do projeto (um nível acima de src/)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PASTA_IMAGENS = os.path.join(BASE_DIR, "assets", "images")
PASTA_SONS = os.path.join(BASE_DIR, "assets", "sounds")

# Som único tocado ao coletar qualquer item (arquivo em assets/sounds/)
SOM_COLETA = "coletar_brilho.wav"
VOLUME_COLETA = 0.6  # de 0.0 a 1.0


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
        self.tempo = 0
        self.raio = random.randint(2, 4)
        self.image = pygame.Surface((self.raio * 2, self.raio * 2), pygame.SRCALPHA)        
        self.rect = self.image.get_rect(center=self.pos)

    def update(self, dt=1 / 60):
        self.tempo += dt
        if self.tempo >= self.duracao:
            self.kill()
            return
        self.pos += self.vel * dt
        self.vel *= 0.92  # desacelera
        alfa = int(255 * (1 - self.tempo / self.duracao))
        self.image.fill((0, 0, 0, 0))
        pygame.draw.circle(self.image, (*self.cor, alfa), (self.raio, self.raio), self.raio)
        self.rect.center = self.pos


class TextoFlutuante(pygame.sprite.Sprite):
    """Texto que sobe e some (ex.: '+ Água')."""

    _fonte = None

    def __init__(self, centro, texto, cor):
        super().__init__()
        if TextoFlutuante._fonte is None:
            TextoFlutuante._fonte = pygame.font.Font(None, 24)
        self.base = TextoFlutuante._fonte.render(texto, True, cor)
        self.image = self.base.copy()
        self.pos = pygame.Vector2(centro)
        self.rect = self.image.get_rect(center=self.pos)
        self.duracao = 0.9
        self.tempo = 0

    def update(self, dt=1 / 60):
        self.tempo += dt
        if self.tempo >= self.duracao:
            self.kill()
            return
        self.pos.y -= 40 * dt
        self.image = self.base.copy()
        self.image.set_alpha(int(255 * (1 - self.tempo / self.duracao)))
        self.rect.center = self.pos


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


class Coletavel(pygame.sprite.Sprite):
    """Classe base dos itens coletáveis."""

    tipo = "base"                    # identificador usado no Inventario/HUD
    nome = "Item"                    # nome exibido ao jogador
    arquivo_imagem = None            # nome do arquivo em assets/images/
    cor = (255, 255, 255)            # cor do placeholder e dos efeitos
    quantidade = 0                   # quanto o item recupera

    DURACAO_COLETA = 0.4             # segundos da animação de coleta
    _cache_imagens = {}              # evita recarregar a mesma imagem
    _som_coleta = None               # som compartilhado por todos os itens
    _som_carregado = False

    def __init__(self, x, y, tamanho=(32, 32)):
        super().__init__()

        self.imagem_base = self._carregar_imagem(tamanho)
        self.image = self.imagem_base
        self.imagem = self.imagem_base   # o painel dos colegas lê .imagem
        self.rect = self.image.get_rect(topleft=(x, y))

        self.y_inicial = float(y)
        self.tempo_idle = random.uniform(0, math.tau)  # cada item flutua em fase diferente
        self.coletado = False
        self.tempo_coleta = 0.0

    # ---------- recursos (imagem e som) ----------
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
                print(f"[aviso] Imagem não encontrada: {caminho}. Usando placeholder.")

        if imagem is None:
            imagem = pygame.Surface(tamanho, pygame.SRCALPHA)
            centro = (tamanho[0] // 2, tamanho[1] // 2)
            pygame.draw.circle(imagem, cls.cor, centro, tamanho[0] // 2 - 2)

        cls._cache_imagens[chave] = imagem
        return imagem

    @staticmethod
    def _carregar_som():
        """Carrega o som de coleta uma única vez e reaproveita nas próximas."""
        if Coletavel._som_carregado:
            return Coletavel._som_coleta

        Coletavel._som_carregado = True   # marca já, para não repetir o aviso
        caminho = os.path.join(PASTA_SONS, SOM_COLETA)
        try:
            som = pygame.mixer.Sound(caminho)
            som.set_volume(VOLUME_COLETA)
            Coletavel._som_coleta = som
        except (pygame.error, FileNotFoundError):
            print(f"[aviso] Som não encontrado: {caminho}")
        return Coletavel._som_coleta

    def _tocar_som(self):
        som = self._carregar_som()
        if som:
            som.play()

    # ---------- coleta ----------
    def coletar(self, jogador):
        """Guarda o item no inventário, toca o som e inicia a animação.
        Retorna True se conseguiu."""
        if self.coletado:
            return False             # já está sumindo, não coleta de novo
        if jogador.inventory.adicionar(self.tipo):
            self.coletado = True
            self.tempo_coleta = 0.0
            self._criar_efeitos()
            self._tocar_som()
            return True
        return False                 # inventário cheio: o item continua no chão

    def _criar_efeitos(self):
        """Cria partículas e texto nos mesmos grupos em que o item está."""
        grupos = self.groups()
        for _ in range(10):
            Particula(self.rect.center, self.cor).add(*grupos)
        TextoFlutuante(
            (self.rect.centerx, self.rect.top), f"+ {self.nome}", self.cor
        ).add(*grupos)

    # ---------- animação ----------
    def update(self, dt=1 / 60):
        if self.coletado:
            self._animar_coleta(dt)
        else:
            self._animar_idle(dt)

    def _animar_idle(self, dt):
        self.tempo_idle += dt * 3
        self.rect.y = round(self.y_inicial + math.sin(self.tempo_idle) * 3)

    def _animar_coleta(self, dt):
        self.tempo_coleta += dt
        progresso = min(self.tempo_coleta / self.DURACAO_COLETA, 1.0)
        if progresso >= 1.0:
            self.kill()
            return

        escala = 1.0 - 0.5 * progresso           # encolhe até 50%
        w = max(1, int(self.imagem_base.get_width() * escala))
        h = max(1, int(self.imagem_base.get_height() * escala))
        self.image = pygame.transform.smoothscale(self.imagem_base, (w, h))
        self.image.set_alpha(int(255 * (1 - progresso)))

        centro_x = self.rect.centerx
        centro_y = self.y_inicial + self.imagem_base.get_height() / 2 - 30 * progresso
        self.rect = self.image.get_rect(center=(centro_x, centro_y))

    # ---------- efeito ao usar ----------
    def apply(self, jogador):
        """Efeito ao USAR o item. Cada subclasse implementa o seu."""
        raise NotImplementedError
        self.imagem = self._criarImagem()
        # tem que chamar rect senão o spritecollide não funciona
        self.rect = self.imagem.get_rect(center=(x, y))

    def _criarImagem(self):
        superficie = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.circle(superficie, self.cor, (12, 12), 11)
        return superficie

    def aplicar(self, jogador):
        """quando pega o item, soma no inventario"""
        jogador.inventario.adicionar(self.tipo)
        jogador.energia = min(jogador.energiaMax, jogador.energia + 30.0)
        if jogador.energia >= 15.0:
            jogador.fadiga = False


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
        # Cantil de explorador em pixel art (formato arredondado com alça e tampa)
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


class Alimento(Coletavel):
    tipo = "alimento"
    nome = "Alimento"
    arquivo_imagem = "alimento.png"
    cor = (220, 60, 60)
    quantidade = 25

    def apply(self, jogador):
        jogador.energy = min(jogador.energy + self.quantidade, jogador.max_energy)

    rotulo = "Açaí"
    cor = (138, 43, 226)

    def aplicar(self, jogador):
        jogador.inventario.adicionar(self.tipo)
        jogador.energia = min(jogador.energiaMax, jogador.energia + 25.0)
        jogador.vida = min(jogador.vidaMax, jogador.vida + 15.0)
        if jogador.energia >= 15.0:
            jogador.fadiga = False

    def _criarImagem(self):
        # Tigela (cuia) de açaí amazônico em pixel art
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
    nome = "Kit de Primeiros Socorros"
    arquivo_imagem = "kit_primeiros_socorros.png"
    cor = (60, 200, 90)
    quantidade = 40

    def apply(self, jogador):
        jogador.health = min(jogador.health + self.quantidade, jogador.max_health)
    def aplicar(self, jogador):
        jogador.inventario.adicionar(self.tipo)
        jogador.vida = min(jogador.vidaMax, jogador.vida + 35.0)

    def _criarImagem(self):
        # Maleta médica de campo em pixel art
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