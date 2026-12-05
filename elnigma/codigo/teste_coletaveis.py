import pygame
from coletaveis import Agua, Alimento, KitPrimeirosSocorros

pygame.mixer.pre_init(44100, -16, 2, 512)   # reduz o atraso do som
pygame.init()
tela = pygame.display.set_mode((400, 200))
pygame.display.set_caption("Teste dos coletáveis (clique nos itens)")
clock = pygame.time.Clock()


# --- jogador falso, só pra testar ---
class InventarioFalso:
    def adicionar(self, tipo):
        print(f"Item guardado: {tipo}")
        return True


class JogadorFalso:
    def __init__(self):
        self.inventory = InventarioFalso()


jogador = JogadorFalso()

itens = pygame.sprite.Group(
    Agua(50, 80),
    Alimento(150, 80),
    KitPrimeirosSocorros(250, 80),
)

rodando = True
while rodando:
    dt = clock.tick(60) / 1000   # segundos desde o último frame

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False
        elif evento.type == pygame.MOUSEBUTTONDOWN:
            for item in itens:
                # só itens (não partículas/texto) têm o método coletar
                if hasattr(item, "coletar") and item.rect.collidepoint(evento.pos):
                    item.coletar(jogador)

    itens.update(dt)

    tela.fill((30, 30, 30))
    itens.draw(tela)
    pygame.display.flip()

pygame.quit()