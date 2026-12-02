import pygame
from coletaveis import Agua, Alimento, KitPrimeirosSocorros

pygame.init()
tela = pygame.display.set_mode((400, 200))
pygame.display.set_caption("Teste dos coletáveis")

itens = pygame.sprite.Group(
    Agua(50, 80),
    Alimento(150, 80),
    KitPrimeirosSocorros(250, 80),
)

rodando = True
while rodando:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False

    tela.fill((30, 30, 30))
    itens.draw(tela)
    pygame.display.flip()

pygame.quit()