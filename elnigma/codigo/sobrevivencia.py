class Sobrevivencia:
    """regras de hidratação da fase (a vida é a do próprio jogador: jogador.vida).

    - começa com 0% de hidratação
    - enquanto a hidratação < 100%, a vida cai sozinha. O ritmo é calculado pra
      vida zerar em 'tempoLimite' segundos (o cronômetro não aparece na tela)
    - com 100% de hidratação a vida para de cair"""

    def __init__(self, tempoLimite=20): #diminui mais o tempoLimite, mais rápido a vida cai
        self.hidratacao = 0.0
        self.perdaPorSegundo = 100 / tempoLimite

    @property
    def hidratado(self):
        return self.hidratacao >= 100

    def atualizar(self, jogador, dt):
        if not self.hidratado:
            jogador.vida = max(0.0, jogador.vida - self.perdaPorSegundo * dt)

    def beberAgua(self, ganho, ultima=False):
        """ultima=True garante os 100% mesmo com arredondamento"""
        self.hidratacao = 100.0 if ultima else min(100.0, self.hidratacao + ganho)