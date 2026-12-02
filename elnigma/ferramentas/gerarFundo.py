"""Script que gera o fundo da fase (amazonia.png, 1920x1080).

Rio seco, lama rachada, poças, canoa, arvores queimadas e fumaça.
O fogo mesmo é feito no jogo (codigo/efeitos.py), aqui é só a imagem parada.

rodar: python ferramentas/gerarFundo.py
precisa do pycairo (pip install pycairo)
"""
import math
import os
import random
import sys

import cairo

fatorEscala = 2                     # 2x a resolução do jogo
largura, altura = 960, 540
chaoY = 500            # altura do chão (tem que bater com a fase)
topoLeito = 418


def hexParaRgb(h, a=1.0):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


def aglomerado(contexto, cx, cy, r, n, sorteio, achatamento=0.8):
    """copa = varios circulos juntos"""
    for _ in range(n):
        a = sorteio.uniform(0, 2 * math.pi)
        d = sorteio.uniform(0, r * 0.75)
        rr = r * sorteio.uniform(0.38, 0.62)
        contexto.new_sub_path()
        contexto.arc(cx + math.cos(a) * d, cy + math.sin(a) * d * achatamento, rr, 0, 2 * math.pi)


def ceu(contexto):
    g = cairo.LinearGradient(0, 0, 0, topoLeito)
    g.add_color_stop_rgba(0.0, *hexParaRgb("4E4A2E"))
    g.add_color_stop_rgba(0.35, *hexParaRgb("9A8A4A"))
    g.add_color_stop_rgba(0.62, *hexParaRgb("E8B06A"))
    g.add_color_stop_rgba(1.0, *hexParaRgb("B49A5A"))
    contexto.set_source(g)
    contexto.rectangle(0, 0, largura, topoLeito + 5)
    contexto.fill()
    brilho = cairo.RadialGradient(560, 300, 10, 560, 300, 330)
    brilho.add_color_stop_rgba(0, *hexParaRgb("FFD27A", 0.8))
    brilho.add_color_stop_rgba(1, *hexParaRgb("FF9A3C", 0.0))
    contexto.set_source(brilho)
    contexto.rectangle(0, 0, largura, topoLeito)
    contexto.fill()


def arvoresDistantes(contexto, sorteio, cor, baseY, quantidade, faixaAltura, faixaLargura, alfa):
    for _ in range(quantidade):
        x = sorteio.uniform(-20, largura + 20)
        h = sorteio.uniform(*faixaAltura)
        w = sorteio.uniform(*faixaLargura)
        contexto.set_source_rgba(*hexParaRgb(cor, alfa))
        contexto.rectangle(x - w / 2, baseY - h, w, h + 10)
        contexto.fill()
        aglomerado(contexto, x, baseY - h, w * 3.2, 7, sorteio)
        contexto.fill()
    # mato do fundo
    contexto.set_source_rgba(*hexParaRgb(cor, alfa))
    for x in range(-20, largura + 40, 34):
        contexto.new_sub_path()
        contexto.arc(x + sorteio.uniform(-8, 8), baseY + sorteio.uniform(-6, 6), sorteio.uniform(22, 36), 0, 2 * math.pi)
    contexto.fill()


def raiosLuz(contexto):
    for x0, w, a in [(250, 38, 0.18), (330, 22, 0.14), (520, 46, 0.16), (640, 24, 0.12), (760, 34, 0.1)]:
        g = cairo.LinearGradient(x0, 0, x0 + 160, 420)
        g.add_color_stop_rgba(0, *hexParaRgb("FFF6C8", a))
        g.add_color_stop_rgba(1, *hexParaRgb("FFF6C8", 0))
        contexto.set_source(g)
        contexto.move_to(x0, -10)
        contexto.line_to(x0 + w, -10)
        contexto.line_to(x0 + w + 190, 430)
        contexto.line_to(x0 + 150, 430)
        contexto.close_path()
        contexto.fill()


def arvoreGrande(contexto, sorteio, x, baseY, larguraTronco, topoY, inclinacao=0.0, estado="seca"):
    """tipo pode ser 'seca' ou 'queimada'"""
    queimada = estado == "queimada"
    # tronco
    if queimada:
        casca, cascaSombra, cascaClara = hexParaRgb("2B2420"), hexParaRgb("161210"), hexParaRgb("C2461E")
    else:
        casca, cascaSombra, cascaClara = hexParaRgb("6B4423"), hexParaRgb("4A2E17"), hexParaRgb("8A5A31")
    tx = x + inclinacao
    contexto.move_to(x - larguraTronco * 1.25, baseY)
    contexto.curve_to(x - larguraTronco * 0.6, baseY - 10, x - larguraTronco * 0.55, baseY - 40, tx - larguraTronco * 0.45, topoY)
    contexto.line_to(tx + larguraTronco * 0.45, topoY)
    contexto.curve_to(x + larguraTronco * 0.55, baseY - 40, x + larguraTronco * 0.6, baseY - 10, x + larguraTronco * 1.3, baseY)
    contexto.close_path()
    contexto.set_source_rgba(*casca)
    contexto.fill_preserve()
    contexto.set_source_rgba(*hexParaRgb("2A1A0E"))
    contexto.set_line_width(2)
    contexto.stroke()
    # sombra
    contexto.move_to(x + larguraTronco * 0.1, baseY - 4)
    contexto.curve_to(x + larguraTronco * 0.35, baseY - 60, tx + larguraTronco * 0.3, topoY + 60, tx + larguraTronco * 0.35, topoY)
    contexto.line_to(tx + larguraTronco * 0.45, topoY)
    contexto.curve_to(x + larguraTronco * 0.55, baseY - 40, x + larguraTronco * 0.6, baseY - 10, x + larguraTronco * 1.2, baseY - 2)
    contexto.close_path()
    contexto.set_source_rgba(*cascaSombra)
    contexto.fill()
    contexto.set_line_width(2)
    for i in range(4):
        yy = topoY + (baseY - topoY) * (0.25 + i * 0.17)
        contexto.move_to(tx - larguraTronco * 0.3, yy)
        contexto.curve_to(tx - larguraTronco * 0.1, yy + 8, tx - larguraTronco * 0.25, yy + 22, tx - larguraTronco * 0.05, yy + 34)
        contexto.set_source_rgba(*cascaClara)
        contexto.stroke()
    # oco no tronco
    if sorteio.random() < 0.5:
        ocoY = topoY + (baseY - topoY) * 0.55
        contexto.new_sub_path()
        contexto.save()
        contexto.translate(tx - larguraTronco * 0.05, ocoY)
        contexto.scale(larguraTronco * 0.22, larguraTronco * 0.34)
        contexto.arc(0, 0, 1, 0, 2 * math.pi)
        contexto.restore()
        contexto.set_source_rgba(*hexParaRgb("2A1A0E"))
        contexto.fill()
    # copa
    if queimada:
        # galhos secos
        contexto.set_source_rgba(*hexParaRgb("1C1714"))
        contexto.set_line_width(4)
        for angulo in (-2.3, -1.9, -1.3, -0.9):
            comprimento = larguraTronco * sorteio.uniform(1.8, 2.6)
            ex, ey = tx + math.cos(angulo) * comprimento, topoY + math.sin(angulo) * comprimento
            contexto.move_to(tx, topoY + 10)
            contexto.curve_to(tx + math.cos(angulo) * comprimento * 0.4, topoY + 6, ex - math.cos(angulo) * 10, ey + 8, ex, ey)
            contexto.stroke()
        for corAtual, dy, escala, n in [("3A2E22", 0, 0.75, 7), ("5A4128", -10, 0.5, 5)]:
            contexto.set_source_rgba(*hexParaRgb(corAtual))
            aglomerado(contexto, tx, topoY + dy, larguraTronco * 3.0 * escala, n, sorteio, 0.5)
            contexto.fill()
        # brasas no tronco
        for _ in range(6):
            yy = sorteio.uniform(topoY + 20, baseY - 30)
            contexto.move_to(tx - larguraTronco * 0.3 + sorteio.uniform(0, larguraTronco * 0.5), yy)
            contexto.rel_line_to(sorteio.uniform(-4, 4), sorteio.uniform(6, 14))
            contexto.set_source_rgba(*hexParaRgb("FF7A2A", 0.9))
            contexto.set_line_width(2)
            contexto.stroke()
        return
    for corAtual, dy, escala, n in [("4A5A1F", 0, 1.0, 10), ("6B7A2A", -8, 0.85, 9), ("A08A35", -18, 0.6, 7)]:
        contexto.set_source_rgba(*hexParaRgb(corAtual))
        aglomerado(contexto, tx, topoY + dy, larguraTronco * 3.4 * escala, n, sorteio, 0.55)
        contexto.fill()


def faixaCopas(contexto, sorteio):
    for corAtual, y, r in [("3A4019", 10, 60), ("56602A", 30, 46), ("8A7A35", 44, 30)]:
        contexto.set_source_rgba(*hexParaRgb(corAtual))
        x = -30
        while x < largura + 60:
            contexto.new_sub_path()
            contexto.arc(x, y + sorteio.uniform(-14, 14), r * sorteio.uniform(0.8, 1.2), 0, 2 * math.pi)
            x += r * sorteio.uniform(0.9, 1.3)
        contexto.fill()
    # cipós pendurados
    contexto.set_line_width(2.2)
    for _ in range(9):
        x = sorteio.uniform(0, largura)
        comprimento = sorteio.uniform(60, 170)
        contexto.move_to(x, 30)
        contexto.curve_to(x + 10, 30 + comprimento * 0.4, x - 10, 30 + comprimento * 0.7, x + 4, 30 + comprimento)
        contexto.set_source_rgba(*hexParaRgb("4A4A22"))
        contexto.stroke()
        for t in range(3, int(comprimento / 18)):
            yy = 30 + t * 18
            contexto.new_sub_path()
            contexto.save()
            contexto.translate(x + math.sin(t) * 5, yy)
            contexto.rotate(0.6 if t % 2 else -0.6)
            contexto.scale(6, 3)
            contexto.arc(0, 0, 1, 0, 2 * math.pi)
            contexto.restore()
        contexto.set_source_rgba(*hexParaRgb("9A8A3A"))
        contexto.fill()


def pedra(contexto, x, y, w, h):
    contexto.move_to(x, y)
    contexto.curve_to(x + w * 0.05, y - h * 0.8, x + w * 0.35, y - h, x + w * 0.6, y - h * 0.95)
    contexto.curve_to(x + w * 0.9, y - h * 0.85, x + w, y - h * 0.4, x + w, y)
    contexto.close_path()
    contexto.set_source_rgba(*hexParaRgb("6F6A5E"))
    contexto.fill_preserve()
    contexto.set_source_rgba(*hexParaRgb("2A251D"))
    contexto.set_line_width(2)
    contexto.stroke()
    contexto.move_to(x + w * 0.55, y)
    contexto.curve_to(x + w * 0.8, y - h * 0.4, x + w * 0.85, y - h * 0.7, x + w * 0.75, y - h * 0.9)
    contexto.curve_to(x + w * 0.95, y - h * 0.7, x + w, y - h * 0.4, x + w, y)
    contexto.close_path()
    contexto.set_source_rgba(*hexParaRgb("4F4A40"))
    contexto.fill()
    # musgo no topo
    contexto.move_to(x + w * 0.08, y - h * 0.62)
    contexto.curve_to(x + w * 0.2, y - h * 1.05, x + w * 0.75, y - h * 1.08, x + w * 0.93, y - h * 0.68)
    contexto.curve_to(x + w * 0.8, y - h * 0.55, x + w * 0.7, y - h * 0.7, x + w * 0.6, y - h * 0.58)
    contexto.curve_to(x + w * 0.45, y - h * 0.72, x + w * 0.3, y - h * 0.5, x + w * 0.08, y - h * 0.62)
    contexto.close_path()
    contexto.set_source_rgba(*hexParaRgb("8A8A3A"))
    contexto.fill()


def arbustos(contexto, sorteio, y, quantidade):
    for _ in range(quantidade):
        x = sorteio.uniform(0, largura)
        r = sorteio.uniform(16, 30)
        contexto.set_source_rgba(*hexParaRgb(sorteio.choice(["5A5A22", "6B5A2A", "4A4A1E"])))
        aglomerado(contexto, x, y, r, 6, sorteio, 0.6)
        contexto.fill()
        contexto.set_source_rgba(*hexParaRgb(sorteio.choice(["8A7A35", "A08A40", "7A6A30"])))
        aglomerado(contexto, x - r * 0.2, y - r * 0.3, r * 0.6, 4, sorteio, 0.6)
        contexto.fill()


def fumaca(contexto, sorteio, x, baseY, alturaFumaca, espalhamento):
    """fumaça subindo"""
    passos = 16
    for i in range(passos):
        t = i / (passos - 1)
        cx = x + math.sin(t * 3.0) * 12 + t * espalhamento
        cy = baseY - t * alturaFumaca
        r = 14 + t * 46
        g = cairo.RadialGradient(cx, cy, 2, cx, cy, r)
        g.add_color_stop_rgba(0, *hexParaRgb("5E5650", 0.42 * (1 - t * 0.6)))
        g.add_color_stop_rgba(1, *hexParaRgb("5E5650", 0.0))
        contexto.set_source(g)
        contexto.arc(cx, cy, r, 0, 2 * math.pi)
        contexto.fill()


def nevoa(contexto):
    """nevoa de fumaça"""
    g = cairo.LinearGradient(0, 0, 0, topoLeito)
    g.add_color_stop_rgba(0, *hexParaRgb("6E625A", 0.35))
    g.add_color_stop_rgba(0.6, *hexParaRgb("C9A27A", 0.18))
    g.add_color_stop_rgba(1, *hexParaRgb("C9A27A", 0.05))
    contexto.set_source(g)
    contexto.rectangle(0, 0, largura, topoLeito)
    contexto.fill()


def arvoreMorta(contexto, x, baseY, h):
    """arvore morta sem folha"""
    contexto.set_source_rgba(*hexParaRgb("4A3A2C", 0.75))
    contexto.set_line_width(5)
    contexto.move_to(x, baseY)
    contexto.line_to(x + 3, baseY - h)
    contexto.stroke()
    contexto.set_line_width(2.5)
    for f, d in [(0.45, -1), (0.6, 1), (0.75, -1), (0.85, 1)]:
        yy = baseY - h * f
        contexto.move_to(x + 2, yy)
        contexto.line_to(x + 2 + d * h * 0.22, yy - h * 0.16)
        contexto.stroke()


def leitoSeco(contexto, sorteio):
    """rio seco com a lama rachada"""
    topo = topoLeito
    # barranco + marca de onde a agua batia antes
    contexto.move_to(0, topo - 8)
    for x in range(0, largura + 40, 40):
        contexto.line_to(x, topo - 8 + math.sin(x * 0.02) * 4)
    contexto.line_to(largura, topo + 26)
    contexto.line_to(0, topo + 26)
    contexto.close_path()
    contexto.set_source_rgba(*hexParaRgb("A88A5A"))
    contexto.fill()
    contexto.rectangle(0, topo + 2, largura, 7)
    contexto.set_source_rgba(*hexParaRgb("6E5A3A"))
    contexto.fill()
    contexto.rectangle(0, topo + 9, largura, 2)
    contexto.set_source_rgba(*hexParaRgb("D8C08A"))
    contexto.fill()
    # rachaduras (menores la atras pra dar perspectiva)
    inicioLeito, fimLeito = topo + 22, chaoY
    linhas = 7
    ys = [inicioLeito + (fimLeito - inicioLeito) * (i / linhas) ** 1.25 for i in range(linhas + 1)]
    pontos = []
    for i, y in enumerate(ys):
        colunas = int(18 - i * 1.2)
        passo = largura / colunas
        linha = []
        for j in range(colunas + 3):
            jx = (j - 1) * passo + sorteio.uniform(-passo * 0.3, passo * 0.3)
            jy = y + (sorteio.uniform(-3, 3) if 0 < i < linhas else 0)
            linha.append((jx, jy))
        pontos.append(linha)
    for i in range(linhas):
        a, b = pontos[i], pontos[i + 1]
        n = min(len(a), len(b)) - 1
        for j in range(n):
            ja = int(j * (len(a) - 1) / n)
            jb = int(j * (len(b) - 1) / n)
            ja2 = int((j + 1) * (len(a) - 1) / n)
            jb2 = int((j + 1) * (len(b) - 1) / n)
            poligono = [a[ja], a[ja2], b[jb2], b[jb]]
            contexto.move_to(*poligono[0])
            for p in poligono[1:]:
                contexto.line_to(*p)
            contexto.close_path()
            sombra = sorteio.choice(["C9A46A", "BE9860", "D4B078", "B38B55"])
            contexto.set_source_rgba(*hexParaRgb(sombra))
            contexto.fill_preserve()
            contexto.set_source_rgba(*hexParaRgb("5A3E22"))
            contexto.set_line_width(1.2 + i * 0.25)
            contexto.stroke()
    aguaRestante(contexto, sorteio)
    # pedras
    for x, y, r in [(95, 470, 10), (300, 452, 7), (350, 488, 12), (680, 470, 9), (905, 486, 11)]:
        contexto.save()
        contexto.translate(x, y)
        contexto.scale(r * 1.4, r)
        contexto.arc(0, 0, 1, math.pi, 2 * math.pi)
        contexto.close_path()
        contexto.restore()
        contexto.set_source_rgba(*hexParaRgb("7A746A"))
        contexto.fill_preserve()
        contexto.set_source_rgba(*hexParaRgb("2A251D"))
        contexto.set_line_width(1.5)
        contexto.stroke()
    canoa(contexto, 640, 452)
    espinhaPeixe(contexto, 270, 484)
    espinhaPeixe(contexto, 860, 470, 0.8)
    # vitorias-regias secas
    for x, y in [(130, 476), (455, 466), (735, 488)]:
        contexto.save()
        contexto.translate(x, y)
        contexto.scale(11, 4)
        contexto.arc(0, 0, 1, 0.3, 2 * math.pi - 0.3)
        contexto.line_to(0, 0)
        contexto.restore()
        contexto.close_path()
        contexto.set_source_rgba(*hexParaRgb("7A5A2A"))
        contexto.fill_preserve()
        contexto.set_source_rgba(*hexParaRgb("3A2A14"))
        contexto.set_line_width(1.2)
        contexto.stroke()


def poca(contexto, x, y, w, h, sorteio):
    """poça de agua"""
    for escala, corAtual in [(1.45, hexParaRgb("8A6A42")), (1.18, hexParaRgb("6E5434"))]:
        contexto.save()
        contexto.translate(x, y)
        contexto.scale(w * escala, h * escala)
        contexto.arc(0, 0, 1, 0, 2 * math.pi)
        contexto.restore()
        contexto.set_source_rgba(*corAtual)
        contexto.fill()
    contexto.save()
    contexto.translate(x, y)
    contexto.scale(w, h)
    contexto.arc(0, 0, 1, 0, 2 * math.pi)
    contexto.restore()
    g = cairo.LinearGradient(0, y - h, 0, y + h)
    g.add_color_stop_rgba(0, *hexParaRgb("6FC6BA"))
    g.add_color_stop_rgba(1, *hexParaRgb("2E8C84"))
    contexto.set_source(g)
    contexto.fill_preserve()
    contexto.set_source_rgba(*hexParaRgb("3A2A18"))
    contexto.set_line_width(1.2)
    contexto.stroke()
    # brilhos na agua
    contexto.set_source_rgba(1, 1, 1, 0.85)
    contexto.set_line_width(1.4)
    contexto.move_to(x - w * 0.5, y - h * 0.25)
    contexto.line_to(x - w * 0.05, y - h * 0.25)
    contexto.stroke()
    if w > 14:
        contexto.set_source_rgba(1, 1, 1, 0.5)
        contexto.move_to(x + w * 0.1, y + h * 0.2)
        contexto.line_to(x + w * 0.45, y + h * 0.2)
        contexto.stroke()


def aguaRestante(contexto, sorteio):
    """agua que sobrou no rio"""
    # filete no meio
    trechos = [(20, 150), (230, 330), (420, 560), (700, 780), (850, 940)]
    for x0, x1 in trechos:
        pontos = []
        for i in range(12):
            t = i / 11
            xx = x0 + (x1 - x0) * t
            yy = 474 + math.sin(xx * 0.035) * 6 + math.sin(xx * 0.011) * 4
            pontos.append((xx, yy))
        for espessura, corAtual in [(9, hexParaRgb("6E5434")), (4.5, hexParaRgb("3E9E94")), (1.4, hexParaRgb("CFF5EC"))]:
            contexto.move_to(*pontos[0])
            for p in pontos[1:]:
                contexto.line_to(*p)
            contexto.set_source_rgba(*corAtual)
            contexto.set_line_width(espessura)
            contexto.stroke()
    # pocinhas espalhadas
    for x, y, w, h in [(180, 458, 34, 5), (300, 488, 18, 3.5), (520, 482, 46, 6), (610, 444, 14, 2.6),
                       (790, 456, 28, 4.5), (905, 488, 20, 3.5), (95, 488, 16, 3), (400, 452, 12, 2.4),
                       (715, 490, 22, 3.8), (265, 446, 10, 2)]:
        poca(contexto, x, y, w, h, sorteio)
    # respingos
    for _ in range(60):
        x = sorteio.uniform(0, largura)
        y = sorteio.uniform(topoLeito + 26, chaoY - 4)
        r = sorteio.uniform(0.8, 2.2)
        contexto.save()
        contexto.translate(x, y)
        contexto.scale(r * 1.8, r * 0.8)
        contexto.arc(0, 0, 1, 0, 2 * math.pi)
        contexto.restore()
        contexto.set_source_rgba(*hexParaRgb("4FAFA4", 0.9))
        contexto.fill()
        contexto.arc(x - r * 0.5, y - r * 0.3, r * 0.35, 0, 2 * math.pi)
        contexto.set_source_rgba(1, 1, 1, 0.8)
        contexto.fill()


def canoa(contexto, x, y):
    """canoa encalhada"""
    contexto.save()
    contexto.translate(x, y)
    contexto.rotate(-0.12)
    contexto.move_to(-62, -8)
    contexto.curve_to(-40, 10, 40, 10, 62, -10)
    contexto.line_to(54, -14)
    contexto.curve_to(30, -4, -30, -4, -54, -12)
    contexto.close_path()
    contexto.set_source_rgba(*hexParaRgb("7A4A26"))
    contexto.fill_preserve()
    contexto.set_source_rgba(*hexParaRgb("2A1A0E"))
    contexto.set_line_width(2)
    contexto.stroke()
    contexto.move_to(-50, -6)
    contexto.curve_to(-20, 4, 20, 4, 50, -7)
    contexto.set_source_rgba(*hexParaRgb("5A3418"))
    contexto.set_line_width(2)
    contexto.stroke()
    # remo largado
    contexto.move_to(-20, 12)
    contexto.line_to(36, 18)
    contexto.set_source_rgba(*hexParaRgb("9A6A3A"))
    contexto.set_line_width(3)
    contexto.stroke()
    contexto.restore()


def espinhaPeixe(contexto, x, y, s=1.0):
    """peixe morto"""
    contexto.save()
    contexto.translate(x, y)
    contexto.scale(s, s)
    contexto.set_source_rgba(*hexParaRgb("E8E0C8"))
    contexto.set_line_width(2)
    contexto.move_to(-14, 0)
    contexto.line_to(12, 0)
    contexto.stroke()
    for i in range(4):
        xx = -8 + i * 5
        contexto.move_to(xx, -5)
        contexto.line_to(xx + 1, 5)
        contexto.stroke()
    contexto.arc(15, 0, 4, 0, 2 * math.pi)
    contexto.fill()
    contexto.move_to(-14, 0)
    contexto.line_to(-20, -5)
    contexto.line_to(-20, 5)
    contexto.close_path()
    contexto.fill()
    contexto.restore()


def chao(contexto, sorteio):
    # terra
    contexto.rectangle(0, chaoY, largura, altura - chaoY)
    contexto.set_source_rgba(*hexParaRgb("7A4A2A"))
    contexto.fill()
    for _ in range(55):
        x = sorteio.uniform(0, largura)
        y = sorteio.uniform(chaoY + 14, altura)
        contexto.new_sub_path()
        contexto.save()
        contexto.translate(x, y)
        contexto.scale(sorteio.uniform(8, 16), sorteio.uniform(4, 7))
        contexto.arc(0, 0, 1, 0, 2 * math.pi)
        contexto.restore()
    contexto.set_source_rgba(*hexParaRgb("5E3720"))
    contexto.fill()
    # grama
    contexto.move_to(0, chaoY - 3)
    contexto.line_to(largura, chaoY - 3)
    contexto.line_to(largura, chaoY + 8)
    x = largura
    while x > 0:
        contexto.curve_to(x - 4, chaoY + 16, x - 8, chaoY + 16, x - 12, chaoY + 8)
        x -= 12
    contexto.close_path()
    contexto.set_source_rgba(*hexParaRgb("A9A848"))
    contexto.fill_preserve()
    contexto.set_source_rgba(*hexParaRgb("2A3A12"))
    contexto.set_line_width(2)
    contexto.stroke()
    contexto.rectangle(0, chaoY - 3, largura, 4)
    contexto.set_source_rgba(*hexParaRgb("CFC872"))
    contexto.fill()
    # capim
    for _ in range(70):
        x = sorteio.uniform(0, largura)
        h = sorteio.uniform(8, 20)
        corAtual = sorteio.choice(["8A9A3A", "B8A848", "C9B05A", "7A8A34"])
        contexto.move_to(x - 4, chaoY)
        contexto.curve_to(x - 3, chaoY - h * 0.6, x - 5, chaoY - h, x - 6, chaoY - h)
        contexto.curve_to(x - 1, chaoY - h * 0.7, x + 1, chaoY - h * 0.4, x, chaoY)
        contexto.move_to(x, chaoY)
        contexto.curve_to(x + 1, chaoY - h * 0.7, x + 3, chaoY - h, x + 6, chaoY - h * 1.1)
        contexto.curve_to(x + 4, chaoY - h * 0.6, x + 4, chaoY - h * 0.3, x + 4, chaoY)
        contexto.close_path()
        contexto.set_source_rgba(*hexParaRgb(corAtual))
        contexto.fill()


def principal(caminhoSaida):
    sorteio = random.Random(7)
    superficie = cairo.ImageSurface(cairo.FORMAT_RGB24, largura * fatorEscala, altura * fatorEscala)
    contexto = cairo.Context(superficie)
    contexto.scale(fatorEscala, fatorEscala)
    contexto.set_antialias(cairo.ANTIALIAS_BEST)
    contexto.set_line_cap(cairo.LINE_CAP_ROUND)
    contexto.set_line_join(cairo.LINE_JOIN_ROUND)

    ceu(contexto)
    arvoresDistantes(contexto, sorteio, "C9B98A", topoLeito - 10, 18, (180, 300), (6, 12), 0.5)
    arvoresDistantes(contexto, sorteio, "8E8A5A", topoLeito - 5, 14, (160, 280), (10, 18), 0.7)
    for x in (120, 390, 610, 780):
        arvoreMorta(contexto, x, topoLeito - 4, sorteio.uniform(140, 200))
    raiosLuz(contexto)
    arvoresDistantes(contexto, sorteio, "5E6A3A", topoLeito, 10, (150, 250), (16, 24), 0.85)
    for x, base, alturaChama, espalhamento in [(215, 160, 170, 60), (690, 150, 160, 80), (330, 410, 260, 40), (560, 412, 220, -30)]:
        fumaca(contexto, sorteio, x, base, alturaChama, espalhamento)
    arbustos(contexto, sorteio, topoLeito - 8, 16)
    pedra(contexto, -10, topoLeito + 6, 150, 105)
    pedra(contexto, 820, topoLeito + 8, 150, 80)
    for x, w, topo, inclinacao, estado in [(70, 30, 120, -6, "seca"), (215, 22, 140, 8, "queimada"),
                                   (470, 38, 110, -4, "seca"), (690, 26, 130, 10, "queimada"),
                                   (860, 32, 115, -6, "seca")]:
        arvoreGrande(contexto, sorteio, x, topoLeito + 2, w, topo, inclinacao, estado)
    faixaCopas(contexto, sorteio)
    nevoa(contexto)
    leitoSeco(contexto, sorteio)
    chao(contexto, sorteio)

    os.makedirs(os.path.dirname(caminhoSaida) or ".", exist_ok=True)
    superficie.write_to_png(caminhoSaida)


if __name__ == "__main__":
    aqui = os.path.dirname(os.path.abspath(__file__))
    caminhoPadrao = os.path.join(aqui, "..", "recursos", "fundos", "amazonia.png")
    principal(sys.argv[1] if len(sys.argv) > 1 else caminhoPadrao)
