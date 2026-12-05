from elnigma.codigo.coletaveis import EFEITOS


class Inventory:
    CAPACIDADE = 8

    def __init__(self):
        self._itens = {"agua": 0, "alimento": 0, "kit": 0}
        self.coletados = {"agua": 0, "alimento": 0, "kit": 0}  # contador do HUD

    def total(self):
        return sum(self._itens.values())

    def adicionar(self, tipo):
        if self.total() >= self.CAPACIDADE:
            return False
        self._itens[tipo] += 1
        self.coletados[tipo] += 1
        return True

    def usar(self, tipo, jogador):
        if self._itens[tipo] > 0:
            self._itens[tipo] -= 1
            EFEITOS[tipo](0, 0).apply(jogador)   # só aplica o efeito