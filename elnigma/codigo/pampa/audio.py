"""
audio.py - efeitos sonoros e música gerados por síntese (sem arquivos de áudio).

Usa só a biblioteca padrão e pygame.mixer. Se o mixer não iniciar (sem placa de
som, por exemplo), todas as funções viram no-ops e o jogo segue sem som.
"""
import math
import random
from array import array
from functools import lru_cache
from operator import add

import pygame

TAXA_PEDIDA = 22050
BPM = 120

VOLUME = {"pulo": 0.45, "nado": 0.5, "splash": 0.7, "dano": 0.8,
          "trovao": 0.9, "vitoria": 0.7, "derrota": 0.7}
INTERVALO_MS = {"pulo": 90, "nado": 120, "splash": 300, "dano": 200, "trovao": 400}
VOLUME_MUSICA = 0.34

_ativo = False
_taxa = TAXA_PEDIDA
_canais = 1
_sons = {}
_musica = None
_ultimo = {}
_vol_atual = None


# ----------------------------------------------------------------------
# Síntese
# ----------------------------------------------------------------------
def _midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def _osc(forma, f0, f1, dur, vol, duty=0.5, ataque=0.004, curva=1.0, vib=0.0):
    """Oscilador ('q' quadrada, 't' triangular, 's' senoide) com glissando de f0 a f1."""
    n = max(1, int(dur * _taxa))
    na = max(1, int(ataque * _taxa))
    amp = 32767 * vol
    saida = [0] * n
    fase = 0.0
    inv = 1.0 / _taxa
    media = 2 * duty - 1                  # tira o nível DC da onda quadrada assimétrica
    esc = 1.0 / (1.0 + abs(media))
    for i in range(n):
        t = i / n
        f = f0 + (f1 - f0) * t
        if vib:
            f *= 1 + vib * math.sin(6.2832 * 5.5 * i * inv)
        fase += f * inv
        p = fase - int(fase)
        if forma == "q":
            v = ((1.0 if p < duty else -1.0) - media) * esc
        elif forma == "t":
            v = 4.0 * abs(p - 0.5) - 1.0
        else:
            v = math.sin(6.2831853 * p)
        env = (1.0 - t) ** curva
        if i < na:
            env *= i / na
        saida[i] = int(amp * v * env)
    return saida


def _ruido(dur, vol, corte=1.0, curva=2.0, ataque=0.002):
    """Ruído branco; corte < 1 aplica um filtro passa-baixa de 1 polo (som mais grave)."""
    n = max(1, int(dur * _taxa))
    na = max(1, int(ataque * _taxa))
    ganho = 32767 * vol * math.sqrt((2 - corte) / corte) * 0.55
    saida = [0] * n
    y = 0.0
    rnd = random.uniform
    for i in range(n):
        y += (rnd(-1, 1) - y) * corte
        env = (1.0 - i / n) ** curva
        if i < na:
            env *= i / na
        v = int(ganho * y * env)
        saida[i] = 32767 if v > 32767 else -32767 if v < -32767 else v
    return saida


def _somar(*listas):
    n = max(len(x) for x in listas)
    saida = [0] * n
    for x in listas:
        saida[:len(x)] = map(add, saida[:len(x)], x)
    return saida


def _juntar(*listas):
    saida = []
    for x in listas:
        saida += x
    return saida


def _silencio(dur):
    return [0] * int(dur * _taxa)


def _criar_som(amostras):
    a = array("h", (32767 if v > 32767 else -32768 if v < -32768 else v for v in amostras))
    if _canais == 2:
        est = array("h", bytes(len(a) * 4))
        est[0::2] = a
        est[1::2] = a
        a = est
    return pygame.mixer.Sound(buffer=a.tobytes())


# ----------------------------------------------------------------------
# Efeitos
# ----------------------------------------------------------------------
def _fx_pulo():
    return _osc("q", 260, 640, 0.15, 0.32, duty=0.25, curva=0.8)


def _fx_nado():
    return _somar(_ruido(0.11, 0.22, 0.25, 1.5), _osc("s", 420, 230, 0.10, 0.18))


def _fx_splash():
    return _somar(_ruido(0.32, 0.5, 0.35, 2.0), _osc("s", 320, 110, 0.22, 0.30, curva=1.5))


def _fx_dano():
    return _somar(_osc("q", 460, 90, 0.30, 0.38, duty=0.125, curva=0.7),
                  _ruido(0.14, 0.35, 0.8, 2.0))


def _fx_trovao():
    dur = 2.4
    n = int(dur * _taxa)
    estrondo = _ruido(dur, 0.7, 0.035, 1.0, 0.05)
    # o estrondo oscila em amplitude, como ecos de trovão
    for i in range(n):
        estrondo[i] = int(estrondo[i] * (0.65 + 0.35 * math.sin(6.2832 * 6.0 * i / _taxa)))
    grave = _osc("s", 52, 28, dur, 0.35, curva=1.2, ataque=0.03)
    estalo = _ruido(0.08, 0.7, 1.0, 3.0)
    return _somar(estrondo, grave, estalo)


def _fx_vitoria():
    notas = [(72, 0.11), (76, 0.11), (79, 0.11), (84, 0.16), (79, 0.09), (84, 0.55)]
    lead = _juntar(*[_osc("q", _midi(m), _midi(m), d, 0.30, duty=0.25, curva=0.5) for m, d in notas])
    base = _juntar(*[_osc("t", _midi(m - 12), _midi(m - 12), d, 0.28, curva=0.5) for m, d in notas])
    return _somar(lead, base)


def _fx_derrota():
    notas = [(67, 0.20), (64, 0.20), (60, 0.22), (55, 0.70)]
    lead = _juntar(*[_osc("q", _midi(m), _midi(m) * (0.96 if m == 55 else 1), d, 0.28,
                          duty=0.5, curva=0.6, vib=0.012 if m == 55 else 0.0) for m, d in notas])
    base = _juntar(*[_osc("t", _midi(m - 12), _midi(m - 12), d, 0.30, curva=0.5) for m, d in notas])
    return _somar(lead, base)


# ----------------------------------------------------------------------
# Música: 8 compassos em lá menor, melodia quadrada, baixo triangular e bateria
# ----------------------------------------------------------------------
# (nota MIDI ou None, duração em colcheias); cada compasso soma 8
MELODIA = [
    [(76, 2), (72, 1), (74, 1), (76, 2), (79, 1), (76, 1)],
    [(77, 2), (72, 1), (69, 1), (72, 2), (69, 2)],
    [(76, 1), (79, 1), (84, 2), (83, 1), (79, 1), (76, 2)],
    [(74, 2), (79, 2), (83, 2), (81, 1), (79, 1)],
    [(81, 2), (76, 1), (72, 1), (76, 2), (81, 2)],
    [(81, 1), (79, 1), (77, 2), (72, 2), (77, 2)],
    [(79, 2), (77, 1), (76, 1), (74, 2), (71, 2)],
    [(76, 2), (80, 1), (83, 1), (88, 2), (86, 1), (83, 1)],
]
# raiz de cada compasso (Am F C G Am F G E) e a quinta acima dela
BAIXO = [45, 41, 48, 43, 45, 41, 43, 40]


@lru_cache(maxsize=None)
def _nota(forma, midi, dur, vol, duty):
    f = _midi(midi)
    return tuple(_osc(forma, f, f, dur, vol, duty=duty, ataque=0.006, curva=0.45))


def _gerar_musica():
    passo = 60.0 / BPM / 2
    total = int(8 * 8 * passo * _taxa)
    mestre = [0] * total

    def colocar(inicio_passo, amostras):
        i = int(inicio_passo * passo * _taxa)
        fim = min(total, i + len(amostras))
        mestre[i:fim] = map(add, mestre[i:fim], amostras[:fim - i])

    chute = _osc("s", 130, 45, 0.11, 0.34, curva=1.4)
    caixa = _somar(_ruido(0.09, 0.20, 0.9, 2.0), _osc("t", 210, 150, 0.06, 0.10))
    chapa = _ruido(0.035, 0.11, 1.0, 1.5)

    for c in range(8):
        base = c * 8
        # melodia
        p = 0
        for nota, dur in MELODIA[c]:
            if nota is not None:
                colocar(base + p, _nota("q", nota, dur * passo * 0.92, 0.17, 0.25))
            p += dur
        # baixo: raiz e quinta em colcheias alternadas
        raiz = BAIXO[c]
        for k, grau in enumerate((0, None, 0, None, 7, None, 0, 7)):
            if grau is not None:
                colocar(base + k, _nota("t", raiz + grau, passo * 0.85, 0.26, 0.5))
        # bateria
        for k in (0, 4):
            colocar(base + k, chute)
        for k in (2, 6):
            colocar(base + k, caixa)
        for k in (1, 3, 5, 7):
            colocar(base + k, chapa)
    return mestre


# ----------------------------------------------------------------------
# Interface do módulo
# ----------------------------------------------------------------------
def preparar():
    """Chamar antes de pygame.init(): pede mixer mono de 16 bits."""
    try:
        pygame.mixer.pre_init(TAXA_PEDIDA, -16, 1, 512)
    except Exception:
        pass


def iniciar():
    """Inicia o mixer e gera todos os sons. Sem placa de som, o áudio fica desligado."""
    global _ativo, _taxa, _canais, _musica
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(TAXA_PEDIDA, -16, 1, 512)
        freq, formato, canais = pygame.mixer.get_init()
        if formato != -16 or canais not in (1, 2):
            return
        _taxa, _canais = freq, canais
        pygame.mixer.set_num_channels(12)
        geradores = {"pulo": _fx_pulo, "nado": _fx_nado, "splash": _fx_splash, "dano": _fx_dano,
                     "trovao": _fx_trovao, "vitoria": _fx_vitoria, "derrota": _fx_derrota}
        for nome, gerar in geradores.items():
            som = _criar_som(gerar())
            som.set_volume(VOLUME[nome])
            _sons[nome] = som
        _musica = _criar_som(_gerar_musica())
        _musica.set_volume(VOLUME_MUSICA)
        _ativo = True
    except Exception:
        _ativo = False


def tocar(nome):
    """Toca um efeito, respeitando um intervalo mínimo entre repetições."""
    if not _ativo:
        return
    agora = pygame.time.get_ticks()
    if agora - _ultimo.get(nome, -10 ** 9) < INTERVALO_MS.get(nome, 0):
        return
    _ultimo[nome] = agora
    som = _sons.get(nome)
    if som is not None:
        som.play()


def musica_iniciar():
    global _vol_atual
    if _ativo and _musica is not None:
        _musica.stop()
        _musica.play(loops=-1)
        _vol_atual = None


def musica_parar():
    if _ativo and _musica is not None:
        _musica.fadeout(300)


def musica_volume(v):
    """Ajusta o volume da música (usado para abaixá-la na tempestade)."""
    global _vol_atual
    if _ativo and _musica is not None and v != _vol_atual:
        _vol_atual = v
        _musica.set_volume(v)
