from collections import deque
import os

import pygame

caminhoPersonagem = os.path.join(os.path.dirname(__file__), "..", "recursos", "personagem", "personagem.png")
TAMANHO_QUADRO = 64
ANCORA_Y = 60

# nome: (fps, se repete)
animacoes = {
    "parado": (4, True),
    "andando": (14, True),
    "correndo": (18, True),
    "pulando": (13, False),
    "aterrissando": (14, False),
    "agachando": (14, False),
    "agachadoParado": (3, True),
    "andandoAgachado": (11, True),
    "caindo": (11, True),
    "olhandoParaCima": (6, False),
    "olhandoParaBaixo": (6, False),
    "virando": (18, False),
}

# Avança pela distância percorrida para não patinar no chão
passadaPx = {"andando": 6.5, "correndo": 5.5, "andandoAgachado": 7}


def _limparFundoBranco(superficie):
    """Remove o fundo branco/acinzentado externo e halos claros nas bordas."""
    w, h = superficie.get_size()
    resultado = superficie.copy()
    visitado = [[False] * h for _ in range(w)]
    fila = deque()

    def ehFundoClaro(c):
        maior = max(c.r, c.g, c.b)
        menor = min(c.r, c.g, c.b)
        return maior >= 180 and menor >= 165 and (maior - menor) <= 38

    for x in range(w):
        for y in (0, h - 1):
            if ehFundoClaro(resultado.get_at((x, y))):
                visitado[x][y] = True
                fila.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not visitado[x][y] and ehFundoClaro(resultado.get_at((x, y))):
                visitado[x][y] = True
                fila.append((x, y))

    while fila:
        x, y = fila.popleft()
        resultado.set_at((x, y), (0, 0, 0, 0))
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not visitado[nx][ny]:
                if ehFundoClaro(resultado.get_at((nx, ny))):
                    visitado[nx][ny] = True
                    fila.append((nx, ny))

    # Remove eventuais pixels de halo claro colados na borda externa
    paraLimpar = []
    for x in range(w):
        for y in range(h):
            c = resultado.get_at((x, y))
            if c.a == 0:
                continue
            maior = max(c.r, c.g, c.b)
            menor = min(c.r, c.g, c.b)
            if menor >= 130 and (maior - menor) <= 32:
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < w and 0 <= ny < h and resultado.get_at((nx, ny)).a == 0:
                        paraLimpar.append((x, y))
                        break
    for x, y in paraLimpar:
        resultado.set_at((x, y), (0, 0, 0, 0))

    return resultado


def _recortarQuadro(planilha, x0, y0, x1, y1, escalaY=1.0):
    """Recorta um quadro de personagem.png e centraliza em 64x64 com pé em y=ANCORA_Y."""
    rect = pygame.Rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1)
    recorte = pygame.Surface(rect.size, pygame.SRCALPHA)
    recorte.blit(planilha, (0, 0), rect)
    recorte = _limparFundoBranco(recorte)

    bbox = recorte.get_bounding_rect()
    if bbox.width == 0 or bbox.height == 0:
        return pygame.Surface((TAMANHO_QUADRO, TAMANHO_QUADRO), pygame.SRCALPHA)

    limpo = pygame.Surface(bbox.size, pygame.SRCALPHA)
    limpo.blit(recorte, (0, 0), bbox)

    if escalaY != 1.0:
        novaAltura = max(1, round(limpo.get_height() * escalaY))
        limpo = pygame.transform.scale(limpo, (limpo.get_width(), novaAltura))

    quadro = pygame.Surface((TAMANHO_QUADRO, TAMANHO_QUADRO), pygame.SRCALPHA)
    destino = limpo.get_rect(midbottom=(TAMANHO_QUADRO // 2, ANCORA_Y))
    quadro.blit(limpo, destino)
    return quadro


def _carregarOriginais():
    """Carrega apenas personagem.png (ignorando as pastas antigas) e monta os ciclos fluidos."""
    planilha = pygame.image.load(caminhoPersonagem).convert_alpha()

    # Grade 3x4 do explorador (lado direito de personagem.png)
    linhas = [(256, 308), (316, 368), (375, 428), (435, 489)]
    colunas = [(206, 238), (245, 276), (281, 313)]

    frente = [_recortarQuadro(planilha, x0, linhas[0][0], x1, linhas[0][1]) for x0, x1 in colunas]
    direita = [_recortarQuadro(planilha, x0, linhas[3][0], x1, linhas[3][1]) for x0, x1 in colunas]
    agachado = [_recortarQuadro(planilha, x0, linhas[3][0], x1, linhas[3][1], escalaY=0.84) for x0, x1 in colunas]
    frenteAgachado = _recortarQuadro(planilha, colunas[1][0], linhas[0][0], colunas[1][1], linhas[0][1], escalaY=0.84)

    # Ciclo fluido de 4 quadros: passo A -> contato -> passo B -> contato
    cicloAndar = [direita[0], direita[1], direita[2], direita[1]]
    cicloAgachado = [agachado[0], agachado[1], agachado[2], agachado[1]]

    return {
        "parado": [frente[1]],
        "andando": cicloAndar,
        "correndo": cicloAndar,
        "pulando": [direita[0], direita[2]],
        "aterrissando": [frenteAgachado, frente[1]],
        "agachando": [frenteAgachado],
        "agachadoParado": [frenteAgachado],
        "andandoAgachado": cicloAgachado,
        "caindo": [direita[2]],
        "olhandoParaCima": [frente[0]],
        "olhandoParaBaixo": [frente[1]],
        "virando": [direita[1]],
    }


class Animador:
    """Cuida dos quadros das animações (tempo em ms) a partir de personagem.png."""

    def __init__(self):
        self._originais = _carregarOriginais()
        self._quadros = {}
        self.tamanho = 0
        self.atual = "parado"
        self.indice = 0
        self.contador = 0.0
        self.terminou = False

    def definirEscala(self, escala):
        tamanho = max(1, round(TAMANHO_QUADRO * escala))
        if tamanho == self.tamanho:
            return
        self.tamanho = tamanho
        # scale (nearest-neighbor) mantém o personagem pixel art nítido
        self._quadros = {
            nome: [pygame.transform.scale(imagem, (tamanho, tamanho)) for imagem in imagens]
            for nome, imagens in self._originais.items()
        }

    def tocar(self, nome, reiniciar=False, inicio=0):
        if nome != self.atual or reiniciar:
            self.atual = nome
            self.indice = inicio % len(self._originais[nome])
            self.contador = 0.0
            self.terminou = False

    def atualizar(self, tempoMs):
        fps, _ = animacoes[self.atual]
        self.avancar(tempoMs / (1000 / fps))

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
