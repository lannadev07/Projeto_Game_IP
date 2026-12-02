import math
import os
import sys

import cairo

larguraImagem = alturaImagem = 512
chaoY = 476          # chão
centroX = 250              # meio do boneco
espessuraContorno = 4.4              # grossura do contorno

# proporções estilo desenho (cabeça e bota grandes)
comprimentoCoxa, comprimentoCanela = 40, 38
comprimentoBraco, comprimentoAntebraco = 33, 28
escalaCabeca = 1.68             # escala da cabeca
escalaTroncoX, escalaTroncoY = 1.14, 0.78   # tronco mais largo e baixo
escalaBota = 1.18             # escala das botas
pontosSola = [(-13 * escalaBota, 15 * escalaBota), (30 * escalaBota, 15 * escalaBota), (35 * escalaBota, 8 * escalaBota)]
_compensacaoContorno = [1.0]           # pro contorno nao engrossar quando escala


def corHex(h, k=1.0):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 * k for i in (0, 2, 4))


corContorno = corHex("1A110B")
paleta = {
    "pele": "F0BC92", "peleSombra": "D89C70",
    "cabelo": "5B3A22", "sobrancelha": "4A2E1A",
    "camisa": "6E8B3D", "camisaSombra": "56702C", "punho": "809E4C",
    "calca": "A8905E", "calcaSombra": "8A744A",
    "bota": "4E3322", "botaSombra": "3A2518", "sola": "24170F",
    "cinto": "3A2A1A", "dourado": "E2B84A",
    "chapeu": "C8A464", "chapeuSombra": "A88848", "faixa": "6B4A2B",
    "bandana": "D9532B", "bandanaSombra": "B23F1F",
    "mochila": "8A5A2E", "mochilaSombra": "6E4622", "saco": "7C8F66",
    "alca": "5A3A1C",
    "iris": "5F9150", "labio": "C98068",
}


def corPaleta(nome, longe=False):
    return corHex(paleta[nome], 0.78 if longe else 1.0)


def girar(x, y, a):
    cosseno, solasPerto = math.cos(a), math.sin(a)
    return (x * cosseno - y * solasPerto, x * solasPerto + y * cosseno)


def segmento(p, anguloGraus, comprimento):
    a = math.radians(anguloGraus)
    return (p[0] + math.sin(a) * comprimento, p[1] + math.cos(a) * comprimento)


# caminhos
def elipse(contexto, cx, cy, rx, ry, angulo=0.0):
    contexto.save()
    contexto.translate(cx, cy)
    contexto.rotate(angulo)
    contexto.scale(rx, ry)
    contexto.new_sub_path()
    contexto.arc(0, 0, 1, 0, 2 * math.pi)
    contexto.restore()


def capsula(contexto, p1, p2, r1, r2):
    angulo = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    contexto.new_sub_path()
    contexto.arc(p2[0], p2[1], r2, angulo - math.pi / 2, angulo + math.pi / 2)
    contexto.arc(p1[0], p1[1], r1, angulo + math.pi / 2, angulo + 3 * math.pi / 2)
    contexto.close_path()


def retanguloArredondado(contexto, x, y, w, h, r):
    contexto.new_sub_path()
    contexto.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    contexto.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    contexto.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    contexto.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    contexto.close_path()


def poligono(contexto, pontos):
    contexto.new_sub_path()
    contexto.move_to(*pontos[0])
    for p in pontos[1:]:
        contexto.line_to(*p)
    contexto.close_path()


def estrela(contexto, cx, cy, r):
    pontos = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pontos.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    poligono(contexto, pontos)


# pintura
def grupo(contexto, itens, deslocamento=(4.6, -3.4)):
    """pinta a forma com contorno e sombra"""
    deslocamento = (deslocamento[0] * _compensacaoContorno[0], deslocamento[1] * _compensacaoContorno[0])
    contexto.new_path()
    for f, _, _ in itens:
        f()
    contexto.set_source_rgb(*corContorno)
    contexto.set_line_width(espessuraContorno * 2 * _compensacaoContorno[0])
    contexto.set_line_join(cairo.LINE_JOIN_ROUND)
    contexto.stroke()
    for f, base, sombra in itens:
        contexto.new_path()
        f()
        contexto.set_source_rgb(*sombra)
        contexto.fill_preserve()
        contexto.save()
        contexto.clip()
        contexto.new_path()
        contexto.translate(*deslocamento)
        f()
        contexto.set_source_rgb(*base)
        contexto.fill()
        contexto.restore()
    contexto.new_path()


def tracarLinha(contexto, pontos, espessura, cor=corContorno, fechar=False):
    contexto.new_path()
    contexto.move_to(*pontos[0])
    for p in pontos[1:]:
        contexto.line_to(*p)
    if fechar:
        contexto.close_path()
    contexto.set_source_rgb(*cor)
    contexto.set_line_width(espessura)
    contexto.set_line_cap(cairo.LINE_CAP_ROUND)
    contexto.set_line_join(cairo.LINE_JOIN_ROUND)
    contexto.stroke()


def preencher(contexto, f, cor, alfa=1.0):
    contexto.new_path()
    f()
    contexto.set_source_rgba(*cor, alfa)
    contexto.fill()


# pose
poseBase = dict(
    inclinacao=3, coxaPerto=4, canelaPerto=-1, pePerto=0, coxaLonge=-4, canelaLonge=-3, peLonge=0,
    bracoPerto=4, antebracoPerto=12, bracoLonge=-3, antebracoLonge=8, inclinacaoCabeca=0, olhar=(1, 0),
    olho="aberto", boca="sorriso", sobrancelha=0, sx=1.0, sy=1.0, elevacao=0,
    ancora="pes", dx=0, respiracao=1.0, vista="perfil",
)


def pontosPerna(quadril, coxa, canela, pe):
    joelho = segmento(quadril, coxa, comprimentoCoxa)
    tornozelo = segmento(joelho, canela, comprimentoCanela)
    a = math.radians(pe)
    solas = [(tornozelo[0] + girar(x, y, a)[0], tornozelo[1] + girar(x, y, a)[1]) for x, y in pontosSola]
    return joelho, tornozelo, solas


def resolverPose(p):
    joelhoPerto, tornozeloPerto, solasPerto = pontosPerna((0, 0), p["coxaPerto"], p["canelaPerto"], p["pePerto"])
    joelhoLonge, tornozeloLonge, solasLonge = pontosPerna((0, 0), p["coxaLonge"], p["canelaLonge"], p["peLonge"])
    # joelho tb conta (quando ta ajoelhado)
    maiorY = max([y for _, y in solasPerto + solasLonge] + [joelhoPerto[1] + 12, joelhoLonge[1] + 12])
    quadrilY = chaoY - maiorY - p["elevacao"]
    if p["ancora"] == "pes":
        quadrilX = centroX - (tornozeloPerto[0] + tornozeloLonge[0]) / 2 + p["dx"]
    else:
        quadrilX = centroX + p["dx"]
    return (quadrilX, quadrilY)


# partes
def desenharPerna(contexto, quadril, coxa, canela, pe, longe):
    joelho, tornozelo, _ = pontosPerna(quadril, coxa, canela, pe)
    grupo(contexto, [
        (lambda: capsula(contexto, quadril, joelho, 15.5, 13.5), corPaleta("calca", longe), corPaleta("calcaSombra", longe)),
        (lambda: capsula(contexto, joelho, tornozelo, 13.5, 12), corPaleta("calca", longe), corPaleta("calcaSombra", longe)),
    ])
    topo = segmento(tornozelo, canela, -16)
    a = math.radians(pe)

    def caminhoPe():
        contexto.save()
        contexto.translate(*tornozelo)
        contexto.rotate(a)
        contexto.scale(escalaBota, escalaBota)
        contexto.new_sub_path()
        contexto.move_to(-12, -8)
        contexto.line_to(-14, 12)
        contexto.curve_to(-14, 14.5, -12, 15, -10, 15)
        contexto.line_to(28, 15)
        contexto.curve_to(34, 15, 36, 10, 34, 5)
        contexto.curve_to(32, 0, 20, -4, 10, -8)
        contexto.close_path()
        contexto.restore()

    grupo(contexto, [
        (lambda: capsula(contexto, tornozelo, topo, 13, 13.5), corPaleta("bota", longe), corPaleta("botaSombra", longe)),
        (caminhoPe, corPaleta("bota", longe), corPaleta("botaSombra", longe)),
    ])
    # sola e cadarco
    contexto.save()
    contexto.new_path()
    caminhoPe()
    contexto.clip()
    contexto.translate(*tornozelo)
    contexto.rotate(a)
    contexto.scale(escalaBota, escalaBota)
    preencher(contexto, lambda: contexto.rectangle(-20, 10, 60, 8), corPaleta("sola", longe))
    tracarLinha(contexto, [(-14, 10), (36, 10)], 2.2)
    contexto.restore()
    contexto.save()
    contexto.translate(*tornozelo)
    contexto.rotate(a)
    contexto.scale(escalaBota, escalaBota)
    for i in range(2):
        tracarLinha(contexto, [(10 + i * 7, -4 + i * 2), (14 + i * 7, -1 + i * 2)], 2, corHex(paleta["dourado"], 0.6 if longe else 0.85))
    contexto.restore()


def desenharBraco(contexto, ombro, braco, antebraco, longe):
    cotovelo = segmento(ombro, braco, comprimentoBraco)
    pulso = segmento(cotovelo, antebraco, comprimentoAntebraco)
    mao = segmento(pulso, antebraco, 7)
    grupo(contexto, [
        (lambda: capsula(contexto, cotovelo, pulso, 9, 8.5), corPaleta("pele", longe), corPaleta("peleSombra", longe)),
        (lambda: elipse(contexto, mao[0], mao[1], 11.5, 11.5), corPaleta("pele", longe), corPaleta("peleSombra", longe)),
        (lambda: capsula(contexto, ombro, cotovelo, 13, 11), corPaleta("camisa", longe), corPaleta("camisaSombra", longe)),
    ])
    c1, c2 = segmento(cotovelo, antebraco, -1), segmento(cotovelo, antebraco, 8)
    grupo(contexto, [(lambda: capsula(contexto, c1, c2, 11, 11), corPaleta("punho", longe), corPaleta("camisa", longe))], deslocamento=(2.5, -2))
    if not longe:
        px = ombro[0] + (cotovelo[0] - ombro[0]) * 0.4
        py = ombro[1] + (cotovelo[1] - ombro[1]) * 0.4
        grupo(contexto, [(lambda: elipse(contexto, px, py, 7.5, 7.5), corHex(paleta["dourado"]), corHex(paleta["dourado"], 0.8))], deslocamento=(1.5, -1))
        preencher(contexto, lambda: elipse(contexto, px, py, 3.5, 3.5), corHex("3E6B2A"))


def desenharCabeca(contexto, p):
    olho, boca, sobrancelha = p["olho"], p["boca"], p["sobrancelha"]
    gx, gy = p["olhar"]

    def formaCabeca():
        """formato da cabeça de lado"""
        contexto.new_sub_path()
        contexto.move_to(25, -46)
        contexto.curve_to(24, -62, 10, -68, -4, -67)      # testa -> topo
        contexto.curve_to(-18, -66, -24, -54, -23, -40)   # topo -> parte de tras
        contexto.curve_to(-22, -28, -19, -19, -13, -13)   # nuca entrando para o pescoco
        contexto.curve_to(-6, -8, 4, -4, 13, -5)          # linha da mandibula
        contexto.curve_to(20, -5.5, 24, -9, 24, -14)      # queixo
        contexto.curve_to(24, -18, 26, -22, 27, -25)      # boca
        contexto.curve_to(31, -25.5, 34, -28.5, 31.5, -32.5)  # ponta do nariz
        contexto.curve_to(29.5, -35, 26.5, -36, 26, -39)  # dorso do nariz
        contexto.curve_to(25.8, -41, 25.4, -43.5, 25, -46)
        contexto.close_path()

    grupo(contexto, [(formaCabeca, corHex(paleta["pele"]), corHex(paleta["peleSombra"]))])
    # cabelo: nuca, costeleta e franja sob a aba
    contexto.save()
    contexto.new_path()
    formaCabeca()
    contexto.clip()
    preencher(contexto, lambda: poligono(contexto, [(-40, -95), (8, -95), (6, -64), (-4, -57), (-11, -54),
                                 (-14, -38), (-12, -22), (-6, -12), (-40, -8)]), corHex(paleta["cabelo"]))
    preencher(contexto, lambda: poligono(contexto, [(-6, -70), (30, -70), (27, -58), (18, -62), (8, -55), (0, -58)]), corHex(paleta["cabelo"]))
    preencher(contexto, lambda: poligono(contexto, [(-6, -56), (0, -56), (0, -40), (-4, -38)]), corHex(paleta["cabelo"]))
    contexto.restore()
    # contorno de novo pq o cabelo cobriu
    contexto.new_path()
    formaCabeca()
    contexto.set_source_rgb(*corContorno)
    contexto.set_line_width(espessuraContorno * _compensacaoContorno[0])
    contexto.stroke()
    # orelha
    grupo(contexto, [(lambda: elipse(contexto, -5, -33, 5.5, 8.5), corHex(paleta["pele"]), corHex(paleta["peleSombra"]))], deslocamento=(1.5, -1))
    tracarLinha(contexto, [(-3, -38), (-7, -34), (-4, -29)], 1.6)
    # olho
    ex, ey = 18, -37
    if olho == "piscando":
        tracarLinha(contexto, [(ex - 5, ey), (ex + 1, ey + 1.5), (ex + 6, ey)], 1.8)
    else:
        h = 6.6 if olho == "arregalado" else 5.8

        def amendoa():
            contexto.new_sub_path()
            contexto.move_to(ex - 6, ey)
            contexto.curve_to(ex - 2, ey - h * 1.25, ex + 4, ey - h * 1.2, ex + 7, ey - 0.5)
            contexto.curve_to(ex + 4, ey + h * 0.85, ex - 2, ey + h * 0.95, ex - 6, ey)
            contexto.close_path()
        contexto.save()
        contexto.new_path()
        amendoa()
        contexto.set_source_rgb(1, 1, 1)
        contexto.fill_preserve()
        contexto.clip()
        ix, iy = ex + 2 + gx * 1.0, ey + gy * 0.9
        preencher(contexto, lambda: elipse(contexto, ix, iy, 4.6, 5.2), corHex(paleta["iris"]))
        preencher(contexto, lambda: elipse(contexto, ix, iy + 1.6, 4.6, 3), corHex(paleta["iris"], 0.8))
        preencher(contexto, lambda: elipse(contexto, ix + 0.4, iy, 2.3, 2.6), corContorno)
        preencher(contexto, lambda: elipse(contexto, ix + 1.5, iy - 1.8, 1.2, 1.2), (1, 1, 1))
        contexto.restore()
        # palpebra
        contexto.new_path()
        contexto.move_to(ex - 6.5, ey + 0.3)
        contexto.curve_to(ex - 2, ey - h * 1.3, ex + 4, ey - h * 1.25, ex + 7.5, ey - 0.8)
        contexto.set_source_rgb(*corContorno)
        contexto.set_line_width(2.4)
        contexto.stroke()
    # sobrancelha
    tracarLinha(contexto, [(11.5, -47 - sobrancelha), (18.5, -50 - sobrancelha * 1.2), (25.5, -48 - sobrancelha)], 3.4, corHex(paleta["sobrancelha"]))
    # bochecha
    preencher(contexto, lambda: elipse(contexto, 16, -25, 5.5, 3.5), (0.93, 0.5, 0.45), 0.22)
    # boca
    if boca == "o":
        contexto.new_path()
        elipse(contexto, 21.5, -17.5, 2.2, 2.8)
        contexto.set_source_rgb(*corHex("6A2A20"))
        contexto.fill_preserve()
        contexto.set_source_rgb(*corContorno)
        contexto.set_line_width(1.4)
        contexto.stroke()
    elif boca == "dentesCerrados":
        tracarLinha(contexto, [(17.5, -18), (24.5, -18.5)], 2)
    else:
        contexto.new_path()
        contexto.move_to(17.5, -18.5)
        contexto.curve_to(19.5, -16.5, 22.5, -16.5, 24.5, -18.8)
        contexto.set_source_rgb(*corHex(paleta["labio"], 0.75))
        contexto.set_line_width(1.7)
        contexto.set_line_cap(cairo.LINE_CAP_ROUND)
        contexto.stroke()
    # chapeu
    def copaChapeu():
        contexto.new_sub_path()
        contexto.move_to(-25, -60)
        contexto.curve_to(-27, -76, -23, -90, -12, -94)
        contexto.curve_to(-4, -97, 0, -90, 4, -90)
        contexto.curve_to(8, -90, 14, -98, 22, -94)
        contexto.curve_to(31, -88, 31, -74, 29, -60)
        contexto.close_path()
    grupo(contexto, [(copaChapeu, corHex(paleta["chapeu"]), corHex(paleta["chapeuSombra"]))])
    contexto.save()
    contexto.new_path()
    copaChapeu()
    contexto.clip()
    preencher(contexto, lambda: contexto.rectangle(-40, -72, 80, 10), corHex(paleta["faixa"]))
    tracarLinha(contexto, [(-40, -72), (40, -72)], 1.8)
    tracarLinha(contexto, [(2, -90), (2, -78)], 1.8, corHex(paleta["chapeuSombra"], 0.85))
    contexto.restore()
    grupo(contexto, [(lambda: elipse(contexto, 3, -61, 52, 8, -0.04), corHex(paleta["chapeu"]), corHex(paleta["chapeuSombra"]))], deslocamento=(0, -2.2))


def cinematicaInversaBraco(ombro, alvo, cotoveloParaTras=True):
    """calcula os angulos do braço pra mão chegar no ponto"""
    comprimento1, comprimento2 = comprimentoBraco, comprimentoAntebraco + 7
    dx, dy = alvo[0] - ombro[0], alvo[1] - ombro[1]
    d = min(math.hypot(dx, dy), comprimento1 + comprimento2 - 0.5)
    base = math.atan2(dx, dy)
    alfa = math.acos(max(-1, min(1, (comprimento1 * comprimento1 + d * d - comprimento2 * comprimento2) / (2 * comprimento1 * d))))
    opcoes = []
    for sinal in (1, -1):
        a = base + sinal * alfa
        cotoveloFrente = (ombro[0] + math.sin(a) * comprimento1, ombro[1] + math.cos(a) * comprimento1)
        anguloAntebraco = math.atan2(alvo[0] - cotoveloFrente[0], alvo[1] - cotoveloFrente[1])
        opcoes.append((cotoveloFrente[0], math.degrees(a), math.degrees(anguloAntebraco)))
    opcoes.sort()
    _, anguloBraco, anguloAntebraco = opcoes[0] if cotoveloParaTras else opcoes[-1]
    return anguloBraco, anguloAntebraco


def desenharPerfil(contexto, p):
    quadril = resolverPose(p)
    inclinacao = math.radians(p["inclinacao"])
    respiracao = p["respiracao"]

    def pontoTronco(x, y):
        rx, ry = girar(x * escalaTroncoX, y * escalaTroncoY * respiracao, inclinacao)
        return (quadril[0] + rx, quadril[1] + ry)

    def naEscalaTronco(f):
        """escala o tronco sem engrossar o contorno"""
        def g():
            contexto.save()
            contexto.scale(escalaTroncoX, escalaTroncoY)
            f()
            contexto.restore()
        return g

    def escalarPontos(pontos):
        return [(x * escalaTroncoX, y * escalaTroncoY) for x, y in pontos]

    joelhos = {
        "Perto": pontosPerna(quadril, p["coxaPerto"], p["canelaPerto"], p["pePerto"])[0],
        "Longe": pontosPerna(quadril, p["coxaLonge"], p["canelaLonge"], p["peLonge"])[0],
    }
    ombros = {"Perto": pontoTronco(0, -90), "Longe": pontoTronco(-6, -92)}
    for lado in ("Perto", "Longe"):
        especificacao = p.get("mao" + lado)
        if especificacao:
            k = joelhos[especificacao[0]]
            anguloBraco, anguloAntebraco = cinematicaInversaBraco(ombros[lado], (k[0] + especificacao[1], k[1] + especificacao[2]))
            p["braco" + lado], p["antebraco" + lado] = anguloBraco, anguloAntebraco

    contexto.save()
    contexto.translate(centroX, chaoY)
    contexto.scale(p["sx"], p["sy"])
    contexto.translate(-centroX, -chaoY)

    # braco e perna do fundo
    desenharBraco(contexto, ombros["Longe"], p["bracoLonge"], p["antebracoLonge"], True)
    desenharPerna(contexto, quadril, p["coxaLonge"], p["canelaLonge"], p["peLonge"], True)

    # mochila e quadril (referencial do tronco)
    contexto.save()
    contexto.translate(*quadril)
    contexto.rotate(inclinacao)
    contexto.scale(1, respiracao)
    grupo(contexto, [
        (naEscalaTronco(lambda: retanguloArredondado(contexto, -46, -96, 28, 62, 9)), corHex(paleta["mochila"]), corHex(paleta["mochilaSombra"])),
        (naEscalaTronco(lambda: capsula(contexto, (-46, -105), (-20, -105), 9, 9)), corHex(paleta["saco"]), corHex(paleta["saco"], 0.8)),
    ])
    grupo(contexto, [(naEscalaTronco(lambda: retanguloArredondado(contexto, -48, -92, 30, 22, 7)), corHex(paleta["mochila"], 1.06), corHex(paleta["mochilaSombra"]))])
    preencher(contexto, naEscalaTronco(lambda: retanguloArredondado(contexto, -36, -75, 6, 7, 1.5)), corHex(paleta["dourado"], 0.8))
    tracarLinha(contexto, escalarPontos([(-40, -50), (-24, -50)]), 2.4)
    grupo(contexto, [(naEscalaTronco(lambda: elipse(contexto, 0, -2, 25, 19)), corHex(paleta["calca"]), corHex(paleta["calcaSombra"]))])
    contexto.restore()

    # perna da frente
    desenharPerna(contexto, quadril, p["coxaPerto"], p["canelaPerto"], p["pePerto"], False)

    # pescoco (antes da camisa)
    pivo = pontoTronco(4, -104)
    anguloCabeca = inclinacao * 0.4 - math.radians(p["inclinacaoCabeca"])
    deslocamentoPescoco = girar(-2 * escalaCabeca, -6 * escalaCabeca, anguloCabeca)
    topoPescoco = (pivo[0] + deslocamentoPescoco[0], pivo[1] + deslocamentoPescoco[1])
    grupo(contexto, [(lambda: capsula(contexto, pontoTronco(3, -96), topoPescoco, 10, 10), corHex(paleta["pele"]), corHex(paleta["peleSombra"]))])

    # camisa e cinto
    contexto.save()
    contexto.translate(*quadril)
    contexto.rotate(inclinacao)
    contexto.scale(1, respiracao)

    def camisa():
        contexto.new_sub_path()
        contexto.move_to(-21, -10)
        contexto.curve_to(-26, -40, -27, -75, -21, -100)
        contexto.curve_to(-12, -108, 4, -108, 12, -103)
        contexto.curve_to(26, -92, 28, -60, 24, -10)
        contexto.close_path()
    grupo(contexto, [(naEscalaTronco(camisa), corHex(paleta["camisa"]), corHex(paleta["camisaSombra"]))])
    tracarLinha(contexto, escalarPontos([(2, -88), (17, -88), (17, -70), (2, -70)]), 2.4, corContorno, fechar=True)
    tracarLinha(contexto, escalarPontos([(2, -82), (17, -82)]), 2.4)
    estrelaX, estrelaY = escalarPontos([(17, -52)])[0]
    grupo(contexto, [(lambda: estrela(contexto, estrelaX, estrelaY, 7.5), corHex(paleta["dourado"]), corHex(paleta["dourado"], 0.8))], deslocamento=(1.5, -1.2))
    contexto.new_path()
    a1, a2, a3, a4 = escalarPontos([(-11, -104), (-6, -88), (2, -74), (8, -58)])
    contexto.move_to(*a1)
    contexto.curve_to(*a2, *a3, *a4)
    contexto.set_source_rgb(*corContorno)
    contexto.set_line_width(11)
    contexto.stroke_preserve()
    contexto.set_source_rgb(*corHex(paleta["alca"]))
    contexto.set_line_width(6)
    contexto.stroke()
    grupo(contexto, [(naEscalaTronco(lambda: retanguloArredondado(contexto, -24, -19, 50, 14, 3)), corHex(paleta["cinto"]), corHex(paleta["cinto"], 0.8))], deslocamento=(0, -1.2))
    grupo(contexto, [(naEscalaTronco(lambda: retanguloArredondado(contexto, 10, -21, 14, 18, 3)), corHex(paleta["dourado"]), corHex(paleta["dourado"], 0.78))], deslocamento=(1.2, -1.2))
    preencher(contexto, naEscalaTronco(lambda: retanguloArredondado(contexto, 13.5, -17, 7, 10, 1.5)), corHex(paleta["cinto"]))
    grupo(contexto, [
        (naEscalaTronco(lambda: capsula(contexto, (-12, -103), (12, -102), 6.5, 6.5)), corHex(paleta["bandana"]), corHex(paleta["bandanaSombra"])),
        (naEscalaTronco(lambda: poligono(contexto, [(6, -104), (22, -100), (13, -84)])), corHex(paleta["bandana"]), corHex(paleta["bandanaSombra"])),
    ], deslocamento=(1.8, -1.4))
    contexto.restore()

    # cabeca
    contexto.save()
    contexto.translate(*pivo)
    contexto.rotate(anguloCabeca)
    contexto.scale(escalaCabeca, escalaCabeca)
    _compensacaoContorno[0] = 1 / escalaCabeca
    desenharCabeca(contexto, p)
    _compensacaoContorno[0] = 1.0
    contexto.restore()

    # braco da frente
    desenharBraco(contexto, ombros["Perto"], p["bracoPerto"], p["antebracoPerto"], False)
    contexto.restore()


def desenharFrente(contexto):
    x = centroX
    alturaImagem = chaoY - (comprimentoCoxa + comprimentoCanela + 15 * escalaBota)       # altura do quadril
    joelhoY, tornozeloY = alturaImagem + comprimentoCoxa, alturaImagem + comprimentoCoxa + comprimentoCanela
    for s in (-1, 1):
        grupo(contexto, [
            (lambda s=s: capsula(contexto, (x + s * 15, alturaImagem + 2), (x + s * 16, joelhoY), 15.5, 13.5), corHex(paleta["calca"]), corHex(paleta["calcaSombra"])),
            (lambda s=s: capsula(contexto, (x + s * 16, joelhoY), (x + s * 16, tornozeloY), 13.5, 12), corHex(paleta["calca"]), corHex(paleta["calcaSombra"])),
        ])
        grupo(contexto, [
            (lambda s=s: capsula(contexto, (x + s * 16, tornozeloY + 2), (x + s * 16, tornozeloY - 14), 13.5, 13.5), corHex(paleta["bota"]), corHex(paleta["botaSombra"])),
            (lambda s=s: elipse(contexto, x + s * 17, chaoY - 12, 17, 13), corHex(paleta["bota"]), corHex(paleta["botaSombra"])),
        ])
        contexto.save()
        contexto.new_path()
        elipse(contexto, x + s * 17, chaoY - 12, 17, 13)
        contexto.clip()
        preencher(contexto, lambda: contexto.rectangle(x - 60, chaoY - 7, 120, 12), corHex(paleta["sola"]))
        tracarLinha(contexto, [(x - 60, chaoY - 7), (x + 60, chaoY - 7)], 2.6)
        contexto.restore()

    def quadroTronco(funcao):
        """usa as coordenadas antigas (quadril em y=340)"""
        contexto.save()
        contexto.translate(x, alturaImagem)
        contexto.scale(escalaTroncoX, escalaTroncoY)
        contexto.translate(-x, -340)
        _compensacaoContorno[0] = 2 / (escalaTroncoX + escalaTroncoY)
        funcao()
        _compensacaoContorno[0] = 1.0
        contexto.restore()

    quadroTronco(lambda: grupo(contexto, [(lambda: retanguloArredondado(contexto, x - 28, 320, 56, 34, 12), corHex(paleta["calca"]), corHex(paleta["calcaSombra"]))]))
    ombroY = alturaImagem - 92 * escalaTroncoY
    for s in (-1, 1):
        ombroFrente = (x + s * 33, ombroY)
        cotoveloFrente = (x + s * 38, ombroY + comprimentoBraco)
        pulso = (x + s * 40, ombroY + comprimentoBraco + comprimentoAntebraco)
        maoFrente = (x + s * 40.5, ombroY + comprimentoBraco + comprimentoAntebraco + 7)
        grupo(contexto, [
            (lambda cotoveloFrente=cotoveloFrente, pulso=pulso: capsula(contexto, cotoveloFrente, pulso, 9, 8.5), corHex(paleta["pele"]), corHex(paleta["peleSombra"])),
            (lambda maoFrente=maoFrente: elipse(contexto, maoFrente[0], maoFrente[1], 11.5, 11.5), corHex(paleta["pele"]), corHex(paleta["peleSombra"])),
            (lambda ombroFrente=ombroFrente, cotoveloFrente=cotoveloFrente: capsula(contexto, ombroFrente, cotoveloFrente, 13, 11), corHex(paleta["camisa"]), corHex(paleta["camisaSombra"])),
        ])
        grupo(contexto, [(lambda cotoveloFrente=cotoveloFrente: capsula(contexto, (cotoveloFrente[0], cotoveloFrente[1] - 1), (cotoveloFrente[0] + s * 0.5, cotoveloFrente[1] + 8), 11, 11),
                     corHex(paleta["punho"]), corHex(paleta["camisa"]))], deslocamento=(2.5, -2))

    def partesTronco():
        def tronco():
            contexto.new_sub_path()
            contexto.move_to(x - 24, 336)
            contexto.curve_to(x - 28, 300, x - 34, 270, x - 32, 250)
            contexto.curve_to(x - 25, 236, x + 25, 236, x + 32, 250)
            contexto.curve_to(x + 34, 270, x + 28, 300, x + 24, 336)
            contexto.close_path()
        grupo(contexto, [(tronco, corHex(paleta["camisa"]), corHex(paleta["camisaSombra"]))])
        for s in (-1, 1):
            tracarLinha(contexto, [(x + s * 21, 242), (x + s * 19, 300)], 10)
            tracarLinha(contexto, [(x + s * 21, 242), (x + s * 19, 300)], 5.5, corHex(paleta["alca"]))
        tracarLinha(contexto, [(x - 15, 262), (x - 4, 262), (x - 4, 278), (x - 15, 278)], 2.4, fechar=True)
        grupo(contexto, [(lambda: estrela(contexto, x + 10, 290, 7), corHex(paleta["dourado"]), corHex(paleta["dourado"], 0.8))], deslocamento=(1.2, -1))
        grupo(contexto, [(lambda: retanguloArredondado(contexto, x - 26, 318, 52, 14, 3), corHex(paleta["cinto"]), corHex(paleta["cinto"], 0.8))], deslocamento=(0, -1))
        grupo(contexto, [(lambda: retanguloArredondado(contexto, x - 8, 315.5, 16, 19, 3), corHex(paleta["dourado"]), corHex(paleta["dourado"], 0.78))], deslocamento=(1, -1))
        preencher(contexto, lambda: retanguloArredondado(contexto, x - 4, 320, 8, 10, 1.5), corHex(paleta["cinto"]))
        grupo(contexto, [
            (lambda: capsula(contexto, (x - 13, 238), (x + 13, 238), 6.5, 6.5), corHex(paleta["bandana"]), corHex(paleta["bandanaSombra"])),
            (lambda: poligono(contexto, [(x - 11, 239), (x + 11, 239), (x, 258)]), corHex(paleta["bandana"]), corHex(paleta["bandanaSombra"])),
        ], deslocamento=(1.5, -1.2))
    quadroTronco(partesTronco)

    # cabeça de frente
    pivoY = alturaImagem - 104 * escalaTroncoY
    contexto.save()
    contexto.translate(x, pivoY)
    contexto.scale(escalaCabeca, escalaCabeca)
    contexto.translate(-x, -236)
    _compensacaoContorno[0] = 1 / escalaCabeca
    for s in (-1, 1):
        grupo(contexto, [(lambda s=s: elipse(contexto, x + s * 28, 204, 6.5, 9.5), corHex(paleta["pele"]), corHex(paleta["peleSombra"]))], deslocamento=(1.5, -1))
    grupo(contexto, [(lambda: (elipse(contexto, x, 200, 27, 30), elipse(contexto, x, 213, 20, 16), elipse(contexto, x, 224, 9, 6)),
                 corHex(paleta["pele"]), corHex(paleta["peleSombra"]))])
    contexto.save()
    contexto.new_path()
    elipse(contexto, x, 202, 28 - espessuraContorno * 0.35, 31 - espessuraContorno * 0.35)
    contexto.clip()
    preencher(contexto, lambda: poligono(contexto, [(x - 40, 150), (x + 40, 150), (x + 40, 185), (x + 30, 204), (x + 24, 196),
                                 (x + 22, 180), (x + 8, 182), (x - 10, 176), (x - 22, 180), (x - 24, 196),
                                 (x - 30, 204), (x - 40, 185)]), corHex(paleta["cabelo"]))
    contexto.restore()
    for s in (-1, 1):
        ex, ey = x + s * 11, 198
        contexto.save()
        contexto.new_path()
        contexto.move_to(ex - 6.5, ey)
        contexto.curve_to(ex - 3, ey - 6.5, ex + 3, ey - 6.5, ex + 6.5, ey)
        contexto.curve_to(ex + 3, ey + 4.5, ex - 3, ey + 4.5, ex - 6.5, ey)
        contexto.close_path()
        contexto.set_source_rgb(1, 1, 1)
        contexto.fill_preserve()
        contexto.clip()
        preencher(contexto, lambda ex=ex: elipse(contexto, ex, ey, 4.2, 4.6), corHex(paleta["iris"]))
        preencher(contexto, lambda ex=ex: elipse(contexto, ex, ey, 2.1, 2.4), corContorno)
        preencher(contexto, lambda ex=ex: elipse(contexto, ex + 1.2, ey - 1.4, 0.9, 0.9), (1, 1, 1))
        contexto.restore()
        contexto.new_path()
        contexto.move_to(ex - 7, ey + 0.3)
        contexto.curve_to(ex - 3, ey - 7, ex + 3, ey - 7, ex + 7, ey + 0.3)
        contexto.set_source_rgb(*corContorno)
        contexto.set_line_width(2.2)
        contexto.stroke()
        tracarLinha(contexto, [(x + s * 4, 189), (x + s * 11, 187.5), (x + s * 18, 189)], 3.2, corHex(paleta["sobrancelha"]))
    tracarLinha(contexto, [(x - 3, 210), (x, 211.5), (x + 3, 210)], 1.8)
    for s in (-1, 1):
        preencher(contexto, lambda s=s: elipse(contexto, x + s * 16, 211, 5, 3.2), (0.93, 0.5, 0.45), 0.22)
    contexto.new_path()
    contexto.move_to(x - 5, 218)
    contexto.curve_to(x - 2, 220.5, x + 2, 220.5, x + 5, 218)
    contexto.set_source_rgb(*corHex(paleta["labio"], 0.75))
    contexto.set_line_width(1.7)
    contexto.stroke()

    def copaChapeu():
        contexto.new_sub_path()
        contexto.move_to(x - 27, 177)
        contexto.curve_to(x - 29, 160, x - 24, 146, x - 13, 142)
        contexto.curve_to(x - 6, 140, x - 3, 147, x, 147)
        contexto.curve_to(x + 3, 147, x + 6, 140, x + 13, 142)
        contexto.curve_to(x + 24, 146, x + 29, 160, x + 27, 177)
        contexto.close_path()
    grupo(contexto, [(copaChapeu, corHex(paleta["chapeu"]), corHex(paleta["chapeuSombra"]))])
    contexto.save()
    contexto.new_path()
    copaChapeu()
    contexto.clip()
    preencher(contexto, lambda: contexto.rectangle(x - 40, 165, 80, 9), corHex(paleta["faixa"]))
    tracarLinha(contexto, [(x - 40, 165), (x + 40, 165)], 2)
    contexto.restore()
    grupo(contexto, [(lambda: elipse(contexto, x, 177, 54, 8.5), corHex(paleta["chapeu"]), corHex(paleta["chapeuSombra"]))], deslocamento=(0, -2.2))
    _compensacaoContorno[0] = 1.0
    contexto.restore()


# animacoes
def espelharMembros(d):
    m = dict(d)
    for a, b in (("coxaPerto", "coxaLonge"), ("canelaPerto", "canelaLonge"), ("pePerto", "peLonge"),
                 ("bracoPerto", "bracoLonge"), ("antebracoPerto", "antebracoLonge")):
        m[a], m[b] = d.get(b, poseBase[b]), d.get(a, poseBase[a])
    return m


def parado():
    saida = []
    for k in (0, 1.5, 3, 1.5):
        saida.append(dict(coxaPerto=4 + k, canelaPerto=-1 - k, coxaLonge=-4 + k, canelaLonge=-3 - k,
                        bracoPerto=4 + k * 0.8, antebracoPerto=12 + k, bracoLonge=-3 + k * 0.6, antebracoLonge=8 + k,
                        respiracao=1 + k * 0.006, inclinacaoCabeca=-k * 0.4, inclinacao=3 + k * 0.3))
    return saida


def andando():
    # 4 poses + o espelho delas pra outra perna
    contato = dict(inclinacao=4, ancora="quadril", inclinacaoCabeca=1,
                   coxaPerto=30, canelaPerto=10, pePerto=-20, coxaLonge=-22, canelaLonge=-42, peLonge=34,
                   bracoPerto=-24, antebracoPerto=-10, bracoLonge=24, antebracoLonge=50)
    amortecimento = dict(inclinacao=5, ancora="quadril", inclinacaoCabeca=2,
                coxaPerto=20, canelaPerto=-8, pePerto=0, coxaLonge=-12, canelaLonge=-66, peLonge=30,
                bracoPerto=-16, antebracoPerto=0, bracoLonge=17, antebracoLonge=44)
    passagem = dict(inclinacao=4, ancora="quadril", inclinacaoCabeca=0,
                   coxaPerto=4, canelaPerto=-5, pePerto=0, coxaLonge=24, canelaLonge=-42, peLonge=12,
                   bracoPerto=0, antebracoPerto=14, bracoLonge=2, antebracoLonge=22)
    impulso = dict(inclinacao=3, ancora="quadril", inclinacaoCabeca=-1,
              coxaPerto=-12, canelaPerto=-20, pePerto=18, coxaLonge=34, canelaLonge=-4, peLonge=-12,
              bracoPerto=14, antebracoPerto=36, bracoLonge=-14, antebracoLonge=-2)
    posesChave = [contato, amortecimento, passagem, impulso]
    return posesChave + [espelharMembros(k) for k in posesChave]


def correndo():
    # passada longa e joelho alto
    base = dict(inclinacao=14, ancora="quadril", inclinacaoCabeca=10, boca="dentesCerrados")
    f1 = dict(base, coxaPerto=40, canelaPerto=18, pePerto=-6, coxaLonge=-38, canelaLonge=-100, peLonge=50,
              bracoPerto=-58, antebracoPerto=24, bracoLonge=62, antebracoLonge=128)
    f2 = dict(base, inclinacao=16, coxaPerto=10, canelaPerto=-24, pePerto=0, coxaLonge=22, canelaLonge=-112, peLonge=40,
              bracoPerto=-18, antebracoPerto=68, bracoLonge=24, antebracoLonge=104)
    f3 = dict(base, inclinacao=15, elevacao=26, coxaPerto=-44, canelaPerto=-60, pePerto=48, coxaLonge=72, canelaLonge=-6, peLonge=4,
              bracoPerto=58, antebracoPerto=128, bracoLonge=-58, antebracoLonge=24)
    return [f1, f2, f3, espelharMembros(f1), espelharMembros(f2), espelharMembros(f3)]


def pulando():
    return [
        dict(coxaPerto=48, canelaPerto=-38, coxaLonge=44, canelaLonge=-42, inclinacao=28, inclinacaoCabeca=16,
             bracoPerto=-55, antebracoPerto=-35, bracoLonge=-45, antebracoLonge=-25, sx=1.04, sy=0.95, boca="dentesCerrados"),
        dict(coxaPerto=-4, canelaPerto=-6, pePerto=35, coxaLonge=-8, canelaLonge=-10, peLonge=38, inclinacao=10, inclinacaoCabeca=8,
             bracoPerto=92, antebracoPerto=104, bracoLonge=150, antebracoLonge=168, sx=0.97, sy=1.04),
        dict(ancora="quadril", dx=10, elevacao=70, coxaPerto=45, canelaPerto=-15, pePerto=10, coxaLonge=15, canelaLonge=-30,
             peLonge=25, inclinacao=4, inclinacaoCabeca=6, bracoPerto=98, antebracoPerto=112, bracoLonge=160, antebracoLonge=172, sy=1.02, sx=0.99),
        dict(ancora="quadril", dx=10, elevacao=95, coxaPerto=60, canelaPerto=-20, pePerto=5, coxaLonge=45, canelaLonge=-40,
             peLonge=15, inclinacao=6, bracoPerto=88, antebracoPerto=70, bracoLonge=-95, antebracoLonge=-110),
        dict(ancora="quadril", dx=10, elevacao=55, coxaPerto=22, canelaPerto=4, pePerto=-10, coxaLonge=6, canelaLonge=-14,
             peLonge=12, inclinacao=2, inclinacaoCabeca=-6, olhar=(1, 1.5), bracoPerto=78, antebracoPerto=60, bracoLonge=-110, antebracoLonge=-125),
    ]


def aterrissando():
    return [
        dict(coxaPerto=58, canelaPerto=-42, coxaLonge=54, canelaLonge=-46, inclinacao=26, inclinacaoCabeca=14,
             bracoPerto=55, antebracoPerto=40, bracoLonge=35, antebracoLonge=20, sx=1.05, sy=0.93, boca="dentesCerrados"),
        dict(coxaPerto=24, canelaPerto=-18, coxaLonge=20, canelaLonge=-22, inclinacao=10, inclinacaoCabeca=4,
             bracoPerto=15, antebracoPerto=30, bracoLonge=8, antebracoLonge=22, sx=1.01, sy=0.98),
    ]


# agachado: uma perna na frente com o pé no chão, a de tras com o joelho
# quase no chão, e a mão apoiada no joelho
agachadoBase = dict(coxaPerto=80, canelaPerto=12, pePerto=0, coxaLonge=-6, canelaLonge=-118, peLonge=72,
              inclinacao=24, inclinacaoCabeca=14, respiracao=0.95, maoPerto=("Perto", 2, -12), maoLonge=("Longe", 14, -6))


def agachando():
    return [
        dict(coxaPerto=50, canelaPerto=-10, pePerto=0, coxaLonge=0, canelaLonge=-82, peLonge=48,
             inclinacao=14, inclinacaoCabeca=7, respiracao=0.98, maoPerto=("Perto", 12, 2), bracoLonge=-4, antebracoLonge=16),
        dict(agachadoBase),
    ]


def agachadoParado():
    return [dict(agachadoBase),
            dict(agachadoBase, coxaPerto=81, canelaPerto=13, inclinacao=26, respiracao=0.96, inclinacaoCabeca=15,
                 maoPerto=("Perto", 1, -11), maoLonge=("Longe", 14, -4))]


def cinematicaInversaPerna(x, y):
    """calcula coxa e canela pro pé chegar em (x, y)"""
    d = min(math.hypot(x, y), comprimentoCoxa + comprimentoCanela - 0.5)
    base = math.atan2(x, y)
    alfa = math.acos(max(-1, min(1, (comprimentoCoxa ** 2 + d * d - comprimentoCanela ** 2) / (2 * comprimentoCoxa * d))))
    coxa = base + alfa                      # joelho pra frente
    kx, ky = math.sin(coxa) * comprimentoCoxa, math.cos(coxa) * comprimentoCoxa
    canela = math.atan2(x - kx, y - ky)
    return math.degrees(coxa), math.degrees(canela)


def andandoAgachado():
    # pé de apoio volta 50px por quadro pra nao deslizar
    profundidade = 44
    base = dict(ancora="quadril", inclinacao=24, inclinacaoCabeca=14, respiracao=0.95, maoPerto=("Perto", -2, -14))

    def pernas(perto, longe):
        saida = {}
        for lado, (x, y, pe) in (("Perto", perto), ("Longe", longe)):
            t, ombroFrente = cinematicaInversaPerna(x, y)
            saida["coxa" + lado], saida["canela" + lado], saida["pe" + lado] = t, ombroFrente, pe
        return saida

    return [
        dict(base, **pernas((34, profundidade, -6), (-32, profundidade - 8, 32)), bracoLonge=-24, antebracoLonge=12),
        dict(base, **pernas((1, profundidade, 0), (6, profundidade - 18, 12)), bracoLonge=-4, antebracoLonge=32),
        dict(base, **pernas((-32, profundidade - 8, 32), (34, profundidade, -6)), bracoLonge=14, antebracoLonge=52),
        dict(base, **pernas((6, profundidade - 18, 12), (1, profundidade, 0)), bracoLonge=-4, antebracoLonge=32),
    ]


def caindo():
    base = dict(ancora="quadril", elevacao=70, inclinacao=-4, olho="arregalado", boca="o", sobrancelha=3, olhar=(0.5, -1))
    return [
        dict(base, bracoPerto=100, antebracoPerto=125, bracoLonge=-110, antebracoLonge=-140,
             coxaPerto=15, canelaPerto=-15, pePerto=20, coxaLonge=-10, canelaLonge=-35, peLonge=25),
        dict(base, bracoPerto=85, antebracoPerto=110, bracoLonge=-125, antebracoLonge=-155,
             coxaPerto=5, canelaPerto=-25, pePerto=15, coxaLonge=2, canelaLonge=-20, peLonge=20),
        dict(base, bracoPerto=105, antebracoPerto=135, bracoLonge=-100, antebracoLonge=-130,
             coxaPerto=18, canelaPerto=-10, pePerto=22, coxaLonge=-12, canelaLonge=-40, peLonge=28),
    ]


def olhandoParaCima():
    return [dict(inclinacaoCabeca=14, olhar=(1, -1.5), sobrancelha=2),
            dict(inclinacaoCabeca=28, inclinacao=-2, olhar=(1, -2.5), sobrancelha=3, bracoPerto=0, antebracoPerto=6, bracoLonge=-6, antebracoLonge=2)]


def olhandoParaBaixo():
    return [dict(inclinacaoCabeca=-14, inclinacao=5, olhar=(1, 1.5)),
            dict(inclinacaoCabeca=-28, inclinacao=9, olhar=(0.5, 2.5), bracoPerto=8, antebracoPerto=20, bracoLonge=2, antebracoLonge=14)]


def virando():
    return [dict(sx=0.8, inclinacao=0, bracoPerto=0, antebracoPerto=18, bracoLonge=0, antebracoLonge=14, olhar=(-1, 0.5)),
            dict(vista="frente"),
            dict(sx=-0.8, inclinacao=0, bracoPerto=0, antebracoPerto=18, bracoLonge=0, antebracoLonge=14, olhar=(-1, 0.5))]


animacoes = [
    ("parado", "parado", parado), ("andando", "andando", andando), ("correndo", "correndo", correndo),
    ("pulando", "pulando", pulando), ("aterrissando", "aterrissando", aterrissando), ("agachando", "agachando", agachando),
    ("agachadoParado", "agachadoParado", agachadoParado), ("andandoAgachado", "andandoAgachado", andandoAgachado),
    ("caindo", "caindo", caindo), ("olhandoParaCima", "olhandoParaCima", olhandoParaCima),
    ("olhandoParaBaixo", "olhandoParaBaixo", olhandoParaBaixo), ("virando", "virando", virando),
]


def renderizar(pose):
    p = dict(poseBase)
    p.update(pose)
    superficie = cairo.ImageSurface(cairo.FORMAT_ARGB32, larguraImagem, alturaImagem)
    contexto = cairo.Context(superficie)
    contexto.set_antialias(cairo.ANTIALIAS_BEST)
    contexto.set_line_cap(cairo.LINE_CAP_ROUND)
    if p["vista"] == "frente":
        desenharFrente(contexto)
    else:
        desenharPerfil(contexto, p)
    return superficie


def principal(pastaSaida):
    for pasta, prefixo, funcao in animacoes:
        d = os.path.join(pastaSaida, pasta)
        os.makedirs(d, exist_ok=True)
        for i, pose in enumerate(funcao(), 1):
            renderizar(pose).write_to_png(os.path.join(d, f"{prefixo}{i:02d}.png"))


if __name__ == "__main__":
    aqui = os.path.dirname(os.path.abspath(__file__))
    principal(sys.argv[1] if len(sys.argv) > 1 else os.path.join(aqui, "..", "recursos", "personagem"))
