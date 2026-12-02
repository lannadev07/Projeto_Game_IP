import os
import pygame

# Pasta raiz do projeto (um nível acima de src/)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_IMAGENS = os.path.join(BASE_DIR, "assets", "images")


class Coletavel(pygame.sprite.Sprite):
    """Classe base dos itens coletáveis."""

    tipo = "base"                    # identificador usado no Inventario/HUD
    nome = "Item"                    # nome exibido ao jogador
    arquivo_imagem = None            # nome do arquivo em assets/images/
    cor = (255, 255, 255)            # cor do placeholder
    quantidade = 0                   # quanto o item recupera

    _cache_imagens = {}              # evita recarregar a mesma imagem várias vezes

    def __init__(self, x, y, tamanho=(32, 32)):
        super().__init__()
        self.image = self._carregar_imagem(tamanho)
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
                print(f"[aviso] Imagem não encontrada: {caminho}. Usando placeholder.")

        if imagem is None:
            imagem = pygame.Surface(tamanho, pygame.SRCALPHA)
            centro = (tamanho[0] // 2, tamanho[1] // 2)
            pygame.draw.circle(imagem, cls.cor, centro, tamanho[0] // 2 - 2)

        cls._cache_imagens[chave] = imagem
        return imagem

    def coletar(self, jogador):
        """Guarda o item no inventário. Retorna True se conseguiu."""
        if jogador.inventory.adicionar(self.tipo):
            self.kill()              # some do mapa
            return True
        return False                 # inventário cheio: o item continua no chão

    def apply(self, jogador):
        """Efeito ao USAR o item. Cada subclasse implementa o seu."""
        raise NotImplementedError


class Agua(Coletavel):
    tipo = "agua"
    nome = "Água"
    arquivo_imagem = "agua.png"
    cor = (60, 140, 255)
    quantidade = 30

    def apply(self, jogador):
        jogador.hydration = min(jogador.hydration + self.quantidade, jogador.max_hydration)


class Alimento(Coletavel):
    tipo = "alimento"
    nome = "Alimento"
    arquivo_imagem = "alimento.png"
    cor = (220, 60, 60)
    quantidade = 25

    def apply(self, jogador):
        jogador.energy = min(jogador.energy + self.quantidade, jogador.max_energy)


class KitPrimeirosSocorros(Coletavel):
    tipo = "kit"
    nome = "Kit de Primeiros Socorros"
    arquivo_imagem = "kit_primeiros_socorros.png"
    cor = (60, 200, 90)
    quantidade = 40

    def apply(self, jogador):
        jogador.health = min(jogador.health + self.quantidade, jogador.max_health)


# Mapa de tipo -> classe (usado pelo Inventario para aplicar o efeito)
EFEITOS = {
    "agua": Agua,
    "alimento": Alimento,
    "kit": KitPrimeirosSocorros,
}