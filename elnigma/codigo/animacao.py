import os

import pygame

pastaPersonagem = os.path.join(os.path.dirname(__file__), "..", "recursos", "personagem")

# nome: (fps, se repete). o nome é o mesmo da pasta e dos arquivos
animacoes = {
    "parado": (5, True),
    "andando": (8, True),
    "correndo": (12, True),
    "pulando": (10, False),
    "aterrissando": (12, False),
    "agachando": (12, False),
    "agachadoParado": (3, True),
    "andandoAgachado": (8, True),
    "caindo": (8, True),
    "olhandoParaCima": (10, False),
    "olhandoParaBaixo": (10, False),
    "virando": (15, False),
}

# essas aqui avançam pela distancia andada e nao pelo tempo,
# senao o pé fica patinando no chão quando muda a velocidade.
# valor = quantos px (no png de 512) ele anda a cada quadro.
# coloquei um pouco a mais que o passo real pra ficar menos corrido
passadaPx = {"andando": 30, "correndo": 70, "andandoAgachado": 33}


def _carregarOriginais():
    originais = {}
    for nome in animacoes:
        pasta = os.path.join(pastaPersonagem, nome)
        # cuidado: andandoAgachado01.png tambem começa com "andando",
        # por isso checa se depois do nome só tem numero
        arquivos = sorted(arquivo for arquivo in os.listdir(pasta)
                          if arquivo.startswith(nome) and arquivo.endswith(".png")
                          and arquivo[len(nome):-4].isdigit())
        originais[nome] = [pygame.image.load(os.path.join(pasta, arquivo)).convert_alpha() for arquivo in arquivos]
    return originais


class Animador:
    """Cuida dos quadros das animações (tempo em ms).
    Dá pra reescalar quando muda o tamanho da tela (F11)."""

    def __init__(self):
        self._originais = _carregarOriginais()
        self._quadros = {}
        self.tamanho = 0
        self.atual = "parado"
        self.indice = 0
        self.contador = 0.0
        self.terminou = False

    def definirEscala(self, escala):
        tamanho = max(1, round(512 * escala))
        if tamanho == self.tamanho:
            return
        self.tamanho = tamanho
        self._quadros = {
            nome: [pygame.transform.smoothscale(imagem, (tamanho, tamanho)) for imagem in imagens]
            for nome, imagens in self._originais.items()
        }

    def tocar(self, nome, reiniciar=False, inicio=0):
        if nome != self.atual or reiniciar:
            self.atual = nome
            self.indice = inicio
            self.contador = 0.0
            self.terminou = False

    def atualizar(self, tempoMs):
        quadrosPorSegundo, _ = animacoes[self.atual]
        self.avancar(tempoMs / (1000 / quadrosPorSegundo))

    def avancar(self, quadros):
        """avança n quadros (pode ser quebrado, tipo 0.4)"""
        if self.terminou:
            return
        _, repete = animacoes[self.atual]
        total = len(self._originais[self.atual])
        self.contador += quadros
        while self.contador >= 1:
            self.contador -= 1
            self.indice += 1
            if self.indice >= total:
                if repete:
                    self.indice = 0
                else:
                    self.indice = total - 1
                    self.terminou = True
                    return

    def imagem(self, espelhar=False):
        imagem = self._quadros[self.atual][self.indice]
        return pygame.transform.flip(imagem, True, False) if espelhar else imagem
