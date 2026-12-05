"""Script que gera o fundo pixel art 2D da fase (amazonia.png, 1920x1080).

Resolução nativa pixel art: 320x180 (ampliada 6x com NEAREST para 1920x1080),
mantendo pixels nítidos e alinhados à grade 960x540 do jogo (fator 3x).

Inclui:
- Céu tropical vibrante que transiciona para área de queimadas
- Floresta amazônica colorida (sumaúmas, palmeiras, cipós, bromélias, flores)
- Zonas de queimadas com árvores carbonizadas, brasas e solo queimado
  (fogo animado, fumaça, pássaros voando e árvores ao fundo se movendo
   ficam em codigo/efeitos.py)
- Igarapé amazônico com vitórias-régias, canoa e reflexos na água
- Chão de terra e grama alinhado em y=500 (y=166 na grade 320x180)

rodar: python3 elnigma/ferramentas/gerarFundo.py
precisa do Pillow (pip install pillow)
"""
import math
import os
import random
import sys

from PIL import Image

LARGURA_PX = 320
ALTURA_PX = 180
ESCALA_SAIDA = 6          # 320x180 * 6 = 1920x1080
CHAO_Y = 166              # 166 * 3 = 498 (alinha com y=500 no jogo 960x540)
TOPO_RIO = 138


def hexRgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def misturar(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return tuple(round(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


# Matriz de dithering Bayer 2x2 para transições pixel art clássicas
BAYER_2X2 = (
    (0.0, 0.5),
    (0.75, 0.25),
)


def ponto(px, x, y, cor):
    if 0 <= x < LARGURA_PX and 0 <= y < ALTURA_PX:
        px[x, y] = cor


def retangulo(px, x0, y0, w, h, cor):
    for yy in range(max(0, y0), min(ALTURA_PX, y0 + h)):
        for xx in range(max(0, x0), min(LARGURA_PX, x0 + w)):
            px[xx, yy] = cor


def disco(px, cx, cy, r, cor):
    r2 = r * r
    for yy in range(int(cy - r) - 1, int(cy + r) + 2):
        for xx in range(int(cx - r) - 1, int(cx + r) + 2):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r2:
                ponto(px, xx, yy, cor)


def elipse(px, cx, cy, rx, ry, cor):
    if rx <= 0 or ry <= 0:
        return
    for yy in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for xx in range(int(cx - rx) - 1, int(cx + rx) + 2):
            if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0:
                ponto(px, xx, yy, cor)


def linha(px, x0, y0, x1, y1, cor):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        ponto(px, x0, y0, cor)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def desenharCeu(px, sorteio):
    """Céu tropical azul-turquesa na parte viva, transicionando para âmbar/fumaça nas queimadas."""
    faixasVivas = [
        hexRgb("1B6CA8"),
        hexRgb("2892B8"),
        hexRgb("47C4B6"),
        hexRgb("8EE3BA"),
        hexRgb("FCE38A"),
    ]
    faixasQueimada = [
        hexRgb("3A3242"),
        hexRgb("6B3D38"),
        hexRgb("A84A28"),
        hexRgb("D96B27"),
        hexRgb("F4A261"),
    ]

    for y in range(TOPO_RIO + 4):
        ty = y / (TOPO_RIO + 4)
        idxF = ty * (len(faixasVivas) - 1)
        i0 = min(int(idxF), len(faixasVivas) - 2)
        fracY = idxF - i0

        for x in range(LARGURA_PX):
            # Fator de queimada mais forte à direita (x=185..310) e leve no foco menor (x=70..105)
            focoPrincipal = max(0.0, min(1.0, (x - 165) / 85.0))
            focoMenor = math.exp(-((x - 86) / 28.0) ** 2) * 0.35
            fatorFogo = min(1.0, focoPrincipal + focoMenor)

            bayer = BAYER_2X2[y % 2][x % 2]
            iEscolhido = i0 + (1 if fracY > bayer else 0)

            corViva = faixasVivas[iEscolhido]
            corFogo = faixasQueimada[iEscolhido]
            cor = misturar(corViva, corFogo, fatorFogo)
            px[x, y] = cor

    # Sol tropical com halo ditherizado
    solX, solY = 108, 36
    for yy in range(solY - 24, solY + 25):
        for xx in range(solX - 24, solX + 25):
            d = math.hypot(xx - solX, yy - solY)
            if d <= 8:
                ponto(px, xx, yy, hexRgb("FFF6CC"))
            elif d <= 12:
                ponto(px, xx, yy, hexRgb("FFE082"))
            elif d <= 22:
                t = (d - 12) / 10.0
                if (1.0 - t) * 0.65 > BAYER_2X2[yy % 2][xx % 2]:
                    ponto(px, xx, yy, hexRgb("FFD166"))

    # Nuvens pixel art (brancas/douradas à esquerda, alaranjadas/esfumaçadas à direita)
    nuvens = [
        (36, 28, 22, False),
        (98, 20, 16, False),
        (162, 34, 18, False),
        (225, 24, 24, True),
        (285, 36, 20, True),
    ]
    for cx, cy, larguraNuvem, esfumacada in nuvens:
        topo = hexRgb("C9A38D") if esfumacada else hexRgb("FFFDF5")
        base = hexRgb("7A5854") if esfumacada else hexRgb("B8E2DC")
        for dx, dy, r in [(-0.45, 0.15, 0.45), (-0.15, -0.15, 0.55), (0.2, -0.05, 0.5), (0.48, 0.2, 0.4)]:
            elipse(px, cx + dx * larguraNuvem, cy + dy * larguraNuvem, r * larguraNuvem * 0.55, r * larguraNuvem * 0.38, base)
        for dx, dy, r in [(-0.4, 0.05, 0.42), (-0.12, -0.22, 0.52), (0.2, -0.12, 0.46), (0.45, 0.12, 0.36)]:
            elipse(px, cx + dx * larguraNuvem, cy + dy * larguraNuvem - 1, r * larguraNuvem * 0.52, r * larguraNuvem * 0.34, topo)


def desenharFlorestaDistante(px, sorteio):
    """Camadas distantes da floresta amazônica com copas emergentes (sumaúmas)."""
    # Camada mais distante (azulada/esverdeada na névoa)
    for x in range(0, LARGURA_PX, 4):
        fatorFogo = max(0.0, min(1.0, (x - 175) / 80.0))
        cor = misturar(hexRgb("2C7873"), hexRgb("594446"), fatorFogo)
        h = 34 + int(8 * math.sin(x * 0.06) + 5 * math.cos(x * 0.13))
        retangulo(px, x, TOPO_RIO - h, 5, h + 4, cor)
        if x % 24 == 0:
            # Copas emergentes distantes
            elipse(px, x + 2, TOPO_RIO - h - 3, 9, 4, cor)

    # Segunda camada distante (verde-esmeralda profunda / marrom-acinzentada perto do fogo)
    for x in range(-4, LARGURA_PX + 4, 7):
        fatorFogo = max(0.0, min(1.0, (x - 180) / 70.0))
        cor = misturar(hexRgb("1C5D4B"), hexRgb("42312E"), fatorFogo)
        corTopo = misturar(hexRgb("267A5E"), hexRgb("5E4238"), fatorFogo)
        h = 24 + int(7 * math.sin(x * 0.09 + 1.2))
        disco(px, x, TOPO_RIO - h, sorteio.randint(6, 9), cor)
        disco(px, x - 1, TOPO_RIO - h - 2, sorteio.randint(4, 6), corTopo)
        retangulo(px, x - 4, TOPO_RIO - h, 9, h + 2, cor)


def copaPixelArt(px, cx, cy, rx, ry, paleta, sorteio):
    """Desenha uma copa frondosa em clusters de pixel art (4 tons: sombra, base, luz, destaque)."""
    sombra, base, luz, destaque = [hexRgb(c) for c in paleta]
    contorno = hexRgb("0D2E1E")

    # Silhueta/contorno sutil
    for _ in range(9):
        ox = sorteio.randint(-rx // 2, rx // 2)
        oy = sorteio.randint(-ry // 2, ry // 2)
        r = sorteio.randint(max(3, ry // 2), max(5, ry))
        elipse(px, cx + ox, cy + oy + 1, r * 1.25, r * 0.85, contorno)

    # Camada de sombra
    for _ in range(10):
        ox = sorteio.randint(-rx // 2, rx // 2)
        oy = sorteio.randint(-ry // 3, ry // 2)
        r = sorteio.randint(max(3, ry // 2), max(4, ry - 1))
        elipse(px, cx + ox, cy + oy + 1, r * 1.2, r * 0.8, sombra)

    # Camada base
    for _ in range(10):
        ox = sorteio.randint(-rx // 2, rx // 2)
        oy = sorteio.randint(-ry // 2, ry // 3)
        r = sorteio.randint(max(3, ry // 2), max(4, ry - 1))
        elipse(px, cx + ox, cy + oy, r * 1.15, r * 0.78, base)

    # Camada iluminada
    for _ in range(7):
        ox = sorteio.randint(-rx // 2, rx // 3)
        oy = sorteio.randint(-ry // 2, 0)
        r = sorteio.randint(max(2, ry // 3), max(3, ry // 2 + 1))
        elipse(px, cx + ox, cy + oy - 1, r * 1.1, r * 0.7, luz)

    # Destaques de pixels soltos
    for _ in range(14):
        pxX = cx + sorteio.randint(-rx // 2, rx // 2)
        pxY = cy + sorteio.randint(-ry // 2, 0)
        ponto(px, pxX, pxY, destaque)
        if sorteio.random() < 0.5:
            ponto(px, pxX + 1, pxY, destaque)


def desenharSumauma(px, x, baseY, topoY, larguraT, sorteio, queimar=False):
    """Árvore amazônica imponente com raízes tabulares (sapopemas) e copa larga."""
    if queimar:
        casca, cascaSombra, cascaLuz = hexRgb("241B19"), hexRgb("140F0E"), hexRgb("45312B")
    else:
        casca, cascaSombra, cascaLuz = hexRgb("6E472B"), hexRgb("422817"), hexRgb("94643E")
    contorno = hexRgb("1A110B")

    # Tronco com raízes tabulares largas na base
    for y in range(topoY, baseY + 1):
        t = (y - topoY) / max(1, baseY - topoY)
        larguraAtual = larguraT * (0.55 + 0.45 * (t ** 2.2))
        if t > 0.78:
            larguraAtual += larguraT * 1.1 * ((t - 0.78) / 0.22)
        x0 = int(x - larguraAtual)
        x1 = int(x + larguraAtual)
        for xx in range(x0, x1 + 1):
            if xx == x0 or xx == x1:
                ponto(px, xx, y, contorno)
            elif xx > x + larguraAtual * 0.25:
                ponto(px, xx, y, cascaSombra)
            elif xx < x - larguraAtual * 0.35 and (y % 4 != 0):
                ponto(px, xx, y, cascaLuz)
            else:
                ponto(px, xx, y, casca)

    # Textura de casca / brasas se estiver queimando
    if queimar:
        for _ in range(12):
            by = sorteio.randint(topoY + 10, baseY - 6)
            bx = x + sorteio.randint(-max(1, larguraT // 2), max(1, larguraT // 2))
            ponto(px, bx, by, hexRgb("FF5400"))
            ponto(px, bx, by + 1, hexRgb("FFD000"))
            if sorteio.random() < 0.5:
                ponto(px, bx + 1, by, hexRgb("FF8800"))
        # Galhos carbonizados assimétricos e orgânicos
        galhos = [
            (-13, -9, -18, -14),
            (-6, -15, -10, -21),
            (5, -13, 12, -19),
            (12, -7, 17, -11),
        ]
        for gx1, gy1, gx2, gy2 in galhos:
            linha(px, x, topoY + 3, x + gx1, topoY + gy1, hexRgb("1C1412"))
            linha(px, x + gx1, topoY + gy1, x + gx2, topoY + gy2, hexRgb("2E201D"))
            if sorteio.random() < 0.7:
                ponto(px, x + gx1, topoY + gy1 - 1, hexRgb("FF6B1A"))
    else:
        # Copa exuberante em camadas + flores/bromélias tropicais
        copaPixelArt(px, x - 6, topoY + 2, 22, 11, ("124D2B", "1E7A40", "38B058", "8CE063"), sorteio)
        copaPixelArt(px, x + 8, topoY + 4, 20, 10, ("124D2B", "1E7A40", "38B058", "8CE063"), sorteio)
        copaPixelArt(px, x, topoY - 5, 24, 11, ("196336", "28964A", "52C462", "B5E86C"), sorteio)

        # Cipós pendurados com florzinhas
        for cx in (x - 12, x + 10):
            comp = sorteio.randint(18, 34)
            for dy in range(comp):
                ox = int(math.sin(dy * 0.25) * 1.5)
                ponto(px, cx + ox, topoY + 6 + dy, hexRgb("2A6F3B"))
                if dy % 6 == 3:
                    ponto(px, cx + ox + 1, topoY + 6 + dy, hexRgb("72CE63"))
        # Bromélia colorida no tronco
        bx, by = x - larguraT // 2, topoY + (baseY - topoY) // 2
        ponto(px, bx, by, hexRgb("2FA84F"))
        ponto(px, bx - 1, by - 1, hexRgb("FF4D8D"))
        ponto(px, bx, by - 1, hexRgb("FFD166"))


def desenharPalmeira(px, x, baseY, altura, inclinacao, sorteio):
    """Palmeira amazônica (açaí / buriti) estática para compor o fundo."""
    topoX = x + inclinacao
    topoY = baseY - altura
    for i in range(altura):
        t = i / altura
        cx = int(x + inclinacao * (t ** 1.4))
        cy = baseY - i
        ponto(px, cx, cy, hexRgb("5A3B24"))
        ponto(px, cx + 1, cy, hexRgb("3B2516"))
    # Cachos de açaí escuros/roxos
    ponto(px, topoX, topoY + 3, hexRgb("4A1942"))
    ponto(px, topoX + 1, topoY + 4, hexRgb("6A285E"))
    # Folhas em leque
    for ang in (-2.7, -2.2, -1.7, -1.2, -0.6, -0.2):
        comp = sorteio.randint(12, 16)
        for s in range(1, comp):
            fx = int(topoX + math.cos(ang) * s)
            fy = int(topoY + math.sin(ang) * s + (s * s) * 0.03)
            cor = hexRgb("38B058") if s < comp * 0.6 else hexRgb("1E7A40")
            ponto(px, fx, fy, cor)
            ponto(px, fx, fy + 1, hexRgb("14532D"))


def desenharVegetacaoMargem(px, sorteio):
    """Barranco, samambaias, flores tropicais e área queimada na margem do rio."""
    # Barranco de terra
    for x in range(LARGURA_PX):
        queimada = 194 <= x <= 280
        bordaY = TOPO_RIO + int(2 * math.sin(x * 0.05))
        for y in range(bordaY, TOPO_RIO + 8):
            if queimada:
                cor = hexRgb("241C1A") if y < bordaY + 3 else hexRgb("3A2C26")
            else:
                cor = hexRgb("288C46") if y < bordaY + 2 else hexRgb("6B4423")
            ponto(px, x, y, cor)

    # Arbustos, samambaias e flores coloridas (exceto na área queimada)
    coresFlores = ["FF4D8D", "FFD166", "FF6B35", "A663CC", "FF3366"]
    for x in range(4, LARGURA_PX - 4, 7):
        if 196 <= x <= 276:
            # Solo com cinzas e brasas na área de queimada
            if sorteio.random() < 0.45:
                ponto(px, x, TOPO_RIO + 1, hexRgb("FF5400"))
                ponto(px, x + 1, TOPO_RIO + 1, hexRgb("FFD000"))
            continue
        r = sorteio.randint(4, 7)
        y = TOPO_RIO + 1
        disco(px, x, y, r, hexRgb("14532D"))
        disco(px, x - 1, y - 1, max(2, r - 2), hexRgb("2FA84F"))
        if sorteio.random() < 0.55:
            ponto(px, x + sorteio.randint(-2, 2), y - 2, hexRgb("8CE063"))
        if sorteio.random() < 0.45:
            flor = hexRgb(sorteio.choice(coresFlores))
            fx = x + sorteio.randint(-2, 2)
            fy = y - sorteio.randint(1, 3)
            ponto(px, fx, fy, flor)
            ponto(px, fx + 1, fy, flor)


def desenharIgarape(px, sorteio):
    """Igarapé amazônico com água turquesa/esmeralda, reflexos, vitórias-régias e canoa."""
    yIni, yFim = TOPO_RIO + 6, CHAO_Y
    for y in range(yIni, yFim):
        t = (y - yIni) / max(1, yFim - yIni)
        for x in range(LARGURA_PX):
            # Reflexo quente perto da queimada (x=195..275)
            distFogo = max(0.0, 1.0 - abs(x - 235) / 55.0)
            corBase = misturar(hexRgb("115E59"), hexRgb("1D8A82"), t)
            if distFogo > 0 and (x + y) % 3 == 0:
                corBase = misturar(corBase, hexRgb("D96B27"), distFogo * 0.45)
            px[x, y] = corBase

    # Ondinhas e reflexos brilhantes
    for _ in range(75):
        wx = sorteio.randint(4, LARGURA_PX - 14)
        wy = sorteio.randint(yIni + 2, yFim - 3)
        comp = sorteio.randint(4, 12)
        pertoFogo = 195 <= wx <= 275
        corOnda = hexRgb("FFAD5C") if (pertoFogo and sorteio.random() < 0.6) else hexRgb("6EE7D8")
        for dx in range(comp):
            ponto(px, wx + dx, wy, corOnda)

    # Vitórias-régias com flores rosa/brancas
    for vx, vy, r in [(42, 152, 7), (64, 158, 5), (115, 154, 6), (295, 153, 6)]:
        elipse(px, vx, vy + 1, r, max(2, r // 2), hexRgb("0D3D38"))
        elipse(px, vx, vy, r, max(2, r // 2), hexRgb("2FA84F"))
        elipse(px, vx, vy, r - 1, max(1, r // 2 - 1), hexRgb("6BCB5B"))
        # Recorte característico da vitória-régia
        ponto(px, vx + r - 1, vy, hexRgb("18736D"))
        # Flor da vitória-régia
        ponto(px, vx - 1, vy - 1, hexRgb("FF70A6"))
        ponto(px, vx, vy - 1, hexRgb("FFF0F5"))

    # Canoa de madeira amazônica (casco curvado para cima nas pontas)
    cx, cy = 158, 155
    for dx in range(-18, 19):
        curva = int((dx * dx) / 65.0)
        ponto(px, cx + dx, cy - curva - 2, hexRgb("3B2212"))
        ponto(px, cx + dx, cy - curva - 1, hexRgb("8C522B"))
        ponto(px, cx + dx, cy - curva, hexRgb("6B3D1E"))
        ponto(px, cx + dx, cy - curva + 1, hexRgb("24140A"))
    # Remo na canoa
    linha(px, cx - 6, cy + 1, cx + 12, cy + 4, hexRgb("B57B45"))


def desenharChao(px, sorteio):
    """Chão pixel art alinhado em CHAO_Y=166 (y=500 no jogo)."""
    # Terra abaixo da grama
    retangulo(px, 0, CHAO_Y + 3, LARGURA_PX, ALTURA_PX - (CHAO_Y + 3), hexRgb("5C351E"))
    for _ in range(130):
        tx = sorteio.randint(0, LARGURA_PX - 2)
        ty = sorteio.randint(CHAO_Y + 4, ALTURA_PX - 2)
        cor = hexRgb(sorteio.choice(["422414", "754728", "4F2C18"]))
        ponto(px, tx, ty, cor)
        ponto(px, tx + 1, ty, cor)

    # Faixa de grama pixel art com recorte orgânico
    for x in range(LARGURA_PX):
        queimada = 204 <= x <= 268
        queda = 2 + ((x * 7 + (x // 3) * 3) % 3)
        for y in range(CHAO_Y, CHAO_Y + queda + 1):
            if queimada:
                if y == CHAO_Y:
                    cor = hexRgb("594A3C")
                elif y == CHAO_Y + queda:
                    cor = hexRgb("241A15")
                else:
                    cor = hexRgb("3D3028")
            else:
                if y == CHAO_Y:
                    cor = hexRgb("8CE063")
                elif y == CHAO_Y + 1:
                    cor = hexRgb("38B058")
                elif y == CHAO_Y + queda:
                    cor = hexRgb("144D29")
                else:
                    cor = hexRgb("228042")
            ponto(px, x, y, cor)

    # Tufos de capim e florzinhas no chão
    coresFlores = ["FF4D8D", "FFD166", "FF7B54", "48CAE4"]
    for x in range(2, LARGURA_PX - 2, 5):
        if 204 <= x <= 268:
            if sorteio.random() < 0.25:
                ponto(px, x, CHAO_Y - 1, hexRgb("FF6B1A"))
            continue
        if sorteio.random() < 0.65:
            h = sorteio.randint(2, 4)
            for dy in range(1, h + 1):
                ponto(px, x, CHAO_Y - dy, hexRgb("38B058") if dy < h else hexRgb("8CE063"))
        if sorteio.random() < 0.22:
            ponto(px, x + 1, CHAO_Y - 2, hexRgb(sorteio.choice(coresFlores)))


def principal(caminhoSaida):
    sorteio = random.Random(42)
    imagem = Image.new("RGB", (LARGURA_PX, ALTURA_PX))
    px = imagem.load()

    desenharCeu(px, sorteio)
    desenharFlorestaDistante(px, sorteio)

    # Palmeiras estáticas em planos intermediários
    for x, alt, inc in [(46, 52, -4), (112, 48, 5), (176, 56, -3), (298, 50, 4)]:
        desenharPalmeira(px, x, TOPO_RIO + 2, alt, inc, sorteio)

    # Árvores grandes (saudáveis e em áreas de queimada)
    arvores = [
        (20, TOPO_RIO + 3, 38, 8, False),
        (86, TOPO_RIO + 2, 54, 6, True),     # foco menor de queimada ao fundo
        (142, TOPO_RIO + 3, 34, 9, False),
        (214, TOPO_RIO + 3, 46, 7, True),    # zona principal de queimada
        (254, TOPO_RIO + 3, 40, 8, True),    # zona principal de queimada
        (304, TOPO_RIO + 3, 42, 7, False),
    ]
    for x, baseY, topoY, larg, queimar in arvores:
        desenharSumauma(px, x, baseY, topoY, larg, sorteio, queimar=queimar)

    desenharVegetacaoMargem(px, sorteio)
    desenharIgarape(px, sorteio)
    desenharChao(px, sorteio)

    # Amplia com NEAREST para preservar a estética pixel art 2D nítida
    saida = imagem.resize((LARGURA_PX * ESCALA_SAIDA, ALTURA_PX * ESCALA_SAIDA), Image.Resampling.NEAREST)
    os.makedirs(os.path.dirname(caminhoSaida) or ".", exist_ok=True)
    saida.save(caminhoSaida)


if __name__ == "__main__":
    aqui = os.path.dirname(os.path.abspath(__file__))
    caminhoPadrao = os.path.join(aqui, "..", "recursos", "fundos", "amazonia.png")
    principal(sys.argv[1] if len(sys.argv) > 1 else caminhoPadrao)
