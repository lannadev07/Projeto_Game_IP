import pygame
import os


caminhoGarrafaCaatinga = os.path.join(os.path.dirname(__file__),"..","recursos","coletaveis_img","agua_caatinga.png")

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
    """classe mãe dos itens"""

    tipo = "item"
    rotulo = "Item"
    cor = (255, 255, 255)

    def __init__(self, x, y):
        super().__init__()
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


class AguaCaatinga(Agua):
    """Garrafa de água exclusiva da fase da Caatinga."""

    def _criarImagem(self):
        imagem = pygame.image.load(
            caminhoGarrafaCaatinga
        ).convert_alpha()

        imagem = pygame.transform.scale(imagem, (32, 32))

        return imagem

class Alimento(Coletavel):
    tipo = "alimento"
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
    rotulo = "Kit"
    cor = (240, 240, 240)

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


# ordem que aparece no painel
tiposColetaveis = (Agua, Alimento, KitPrimeirosSocorros)
