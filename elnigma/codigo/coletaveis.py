import pygame


class Coletavel(pygame.sprite.Sprite):
    """classe mãe dos itens"""

    tipo = "item"
    rotulo = "Item"
    cor = (255, 255, 255)

    def __init__(self, x, y):
        super().__init__()
        self.imagem = pygame.Surface((22, 22), pygame.SRCALPHA)
        self._desenharIcone()
        # tem que chamar rect senão o spritecollide não funciona
        self.rect = self.imagem.get_rect(center=(x, y))

    def _desenharIcone(self):
        pygame.draw.circle(self.imagem, self.cor, (11, 11), 11)

    def aplicar(self, jogador):
        """quando pega o item, soma no inventario"""
        jogador.inventario.adicionar(self.tipo)


class Agua(Coletavel):
    tipo = "agua"
    rotulo = "Água"
    cor = (60, 150, 255)


class Alimento(Coletavel):
    tipo = "alimento"
    rotulo = "Alimento"
    cor = (250, 200, 50)


class KitPrimeirosSocorros(Coletavel):
    tipo = "kit"
    rotulo = "Kit"
    cor = (240, 240, 240)

    def _desenharIcone(self):
        pygame.draw.rect(self.imagem, self.cor, (0, 0, 22, 22), border_radius=4)
        vermelho = (220, 40, 40)
        pygame.draw.rect(self.imagem, vermelho, (9, 4, 4, 14))
        pygame.draw.rect(self.imagem, vermelho, (4, 9, 14, 4))


# ordem que aparece no painel
tiposColetaveis = (Agua, Alimento, KitPrimeirosSocorros)
