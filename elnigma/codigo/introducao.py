import math
import os
import random
import sys

import pygame

from codigo.telas import interface as telas

# ---------------------------------------------------------------
# CAMINHOS (absolutos: funcionam não importa de onde o jogo rode)
# ---------------------------------------------------------------
PASTA = os.path.dirname(os.path.abspath(__file__))   # elnigma/codigo
RAIZ = os.path.dirname(PASTA)                         # elnigma
PASTA_RECURSOS = os.path.join(RAIZ, "recursos")       # elnigma/recursos

FUNDO_PADRAO = os.path.join(PASTA_RECURSOS, "fundos", "fundo_pampa.png")

# False = cenários desenhados pelo código (sem imagens)
# True  = tenta usar as imagens de arquivo (fundo.png etc.)
USAR_IMAGENS = False

# Fundo de cada bioma (se o arquivo não existir, usa o FUNDO_PADRAO)
FUNDOS_BIOMA = {
    "CAATINGA": os.path.join(PASTA, "fundo_caatinga.png"),
    "PAMPA": os.path.join(PASTA, "fundo_pampa.png"),
    "AMAZÔNIA": os.path.join(PASTA, "fundo_amazonia.png"),
}

# Áudio (se não existir, a introdução roda sem som, sem dar erro)
MUSICA_INTRO = os.path.join(PASTA_RECURSOS, "sons", "musica_intro.ogg")
SOM_SLIDE = os.path.join(PASTA_RECURSOS, "sons", "som_slide.wav")
VOLUME_MUSICA = 0.5

# Fonte: baixe a "Press Start 2P" ou "Silkscreen" no Google Fonts, renomeie para
# "fonte_intro.ttf" e coloque na pasta "elnigma/recursos/" para ficar pixel art grossa!
FONTE_ARQUIVO = os.path.join(PASTA_RECURSOS, "fonte_intro.ttf")
FONTES_SISTEMA = "pressstart2p,vt323,fixedsys,terminal,couriernew,dejavusansmono,monospace"
VOLUME_SOM_SLIDE = 0.6

# ---------------------------------------------------------------
# TEXTOS  (texto, bioma ou None)
# Ordem igual à das fases: Caatinga -> Pampa -> Amazônia
# ---------------------------------------------------------------
SLIDES = [
    ("Há milhares de anos, o oceano Pacífico guarda um segredo...", None),
    ("Quando suas águas se aquecem além do normal, nasce o El Niño.", None),
    ("Ele muda o clima do planeta inteiro, e o Brasil sente o impacto.", None),
    ("Na Caatinga, a seca fica ainda mais severa. Água vira o bem mais precioso.", "CAATINGA"),
    ("No Pampa, o oposto: chuvas intensas causam enchentes e destroem tudo pelo caminho.", "PAMPA"),
    ("Na Amazônia, a chuva diminui. Rios secam e a floresta fica vulnerável ao fogo.", "AMAZÔNIA"),
    ("Três biomas. Três desafios. Um único enigma.", None),
    ("Sua missão: sobreviver a cada fase e desvendar o El Niño.", None),
]

CORES_BIOMA = {
    "CAATINGA": (255, 200, 40),
    "PAMPA": (90, 190, 255),
    "AMAZÔNIA": (70, 220, 100),
}
COR_PADRAO = (200, 200, 200)

# ---------------------------------------------------------------
# AJUSTES DOS EFEITOS (mexa à vontade)
# ---------------------------------------------------------------
VELOCIDADE_FADE = 5        # quanto maior, mais rápido o fade
TEMPO_AUTOMATICO = 3500    # ms parado depois do texto completo
MS_POR_LETRA = 35          # velocidade da máquina de escrever
ESCURECIMENTO = 90         # 0 = fundo claro, 255 = preto total
QTD_PARTICULAS = 60
BIOMAS_COM_TREMOR = ("PAMPA",)   # slides com tremor de tela
INTENSIDADE_TREMOR = 3           # pixels
MARGEM_FUNDO = 12                # sobra da imagem para o tremor não mostrar borda


class Particula:
    """Pontinhos flutuando (poeira, cinzas, folhas...)."""

    def __init__(self, largura, altura):
        self.largura, self.altura = largura, altura
        self.reiniciar(inicial=True)

    def reiniciar(self, inicial=False):
        self.x = random.uniform(0, self.largura)
        self.y = random.uniform(0, self.altura) if inicial else self.altura + 10
        self.vel = random.uniform(0.3, 1.2)
        self.raio = random.choice((1, 1, 2, 3))
        self.deriva = random.uniform(-0.3, 0.3)

    def atualizar(self):
        self.y -= self.vel
        self.x += self.deriva
        if self.y < -10:
            self.reiniciar()

    def desenhar(self, tela, cor):
        pygame.draw.circle(tela, cor, (int(self.x), int(self.y)), self.raio)


def _quebrar_linhas(texto, escala_fonte, largura_max):
    palavras = texto.split()
    linhas, atual = [], ""
    for palavra in palavras:
        teste = f"{atual} {palavra}".strip()
        if telas.largura_texto(teste, escala_fonte) <= largura_max:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def _carregar_fundo(caminho, tamanho, avisar=True):
    """Carrega e redimensiona uma imagem. Retorna None se não achar."""
    try:
        img = pygame.image.load(caminho).convert()
        return pygame.transform.smoothscale(img, tamanho)
    except (pygame.error, FileNotFoundError) as erro:
        if avisar:
            print(f"[introducao] não consegui carregar '{caminho}': {erro}")
        return None


# ---------------------------------------------------------------
# RENDERIZAÇÃO DE TEXTO PIXEL ART ESTILO ARCADE (COM SOMBRA DURA)
# ---------------------------------------------------------------
def _renderizar_pixel_arcade(fonte, texto, cor_principal, cor_sombra, deslocamento=3):
    """Cria uma superfície com sombra pixelada deslocada para a direita."""
    if not texto:
        return pygame.Surface((1, 1), pygame.SRCALPHA)

    surf_frente = fonte.render(texto, False, cor_principal)
    surf_sombra = fonte.render(texto, False, cor_sombra)

    w, h = surf_frente.get_size()
    resultado = pygame.Surface((w + deslocamento, h + deslocamento), pygame.SRCALPHA)

    resultado.blit(surf_sombra, (deslocamento, 1))
    resultado.blit(surf_sombra, (deslocamento, deslocamento))
    resultado.blit(surf_frente, (0, 0))
    return resultado


def _escurecer_cor(cor, fator=0.45):
    """Gera automaticamente a cor da sombra 3D a partir da cor principal."""
    return tuple(max(0, int(c * fator)) for c in cor)


# ---------------------------------------------------------------
# CENÁRIOS DESENHADOS PELO CÓDIGO
# ---------------------------------------------------------------
def _gradiente(largura, altura, paradas):
    """paradas: lista de (posicao 0..1, (r, g, b))."""
    surf = pygame.Surface((largura, altura))
    for y in range(altura):
        t = y / max(1, altura - 1)
        cor = paradas[-1][1]
        for i in range(len(paradas) - 1):
            p0, c0 = paradas[i]
            p1, c1 = paradas[i + 1]
            if p0 <= t <= p1:
                k = (t - p0) / max(1e-6, p1 - p0)
                cor = tuple(int(c0[j] + (c1[j] - c0[j]) * k) for j in range(3))
                break
        pygame.draw.line(surf, cor, (0, y), (largura, y))
    return surf


def _brilho(surf, centro, raio, cor, alpha_max=130):
    """Halo de luz suave (sol, lua, brilho no horizonte)."""
    glow = pygame.Surface((raio * 2, raio * 2), pygame.SRCALPHA)
    for r in range(raio, 0, -3):
        a = int(alpha_max * (1 - r / raio) ** 2)
        pygame.draw.circle(glow, (*cor, a), (raio, raio), r)
    surf.blit(glow, (centro[0] - raio, centro[1] - raio))


def _colinas(surf, y_base, amp, freq, fase, cor):
    w, h = surf.get_size()
    pontos = [(0, h)]
    for x in range(0, w + 8, 8):
        y = y_base + math.sin(x * freq + fase) * amp + math.sin(x * freq * 2.3 + fase * 1.7) * amp * 0.4
        pontos.append((x, y))
    pontos.append((w, h))
    pygame.draw.polygon(surf, cor, pontos)


def _cacto(surf, x, base, h, cor):
    w = max(6, h // 8)
    r = w // 2
    bh = h // 3
    pygame.draw.rect(surf, cor, (x - w // 2, base - h, w, h), border_radius=r)
    y1 = base - int(h * 0.45)
    pygame.draw.rect(surf, cor, (x - w * 2, y1, w * 2, w), border_radius=r)
    pygame.draw.rect(surf, cor, (x - w * 2, y1 - bh, w, bh + w), border_radius=r)
    y2 = base - int(h * 0.62)
    pygame.draw.rect(surf, cor, (x, y2, w * 2, w), border_radius=r)
    pygame.draw.rect(surf, cor, (x + w, y2 - int(bh * 0.8), w, int(bh * 0.8) + w), border_radius=r)


def _arvore(surf, x, base, h, cor, rng):
    w = max(4, h // 14)
    pygame.draw.rect(surf, cor, (x - w // 2, base - h, w, h))
    r = max(10, int(h * 0.42))
    for _ in range(7):
        cx = x + rng.randint(-r, r)
        cy = base - h + rng.randint(-r // 2, r // 2)
        pygame.draw.circle(surf, cor, (cx, cy), rng.randint(int(r * 0.6), r))


def _cenario_neutro(w, h, rng):
    """Oceano Pacífico à noite, com brilho quente no horizonte."""
    surf = _gradiente(w, h, [(0, (4, 8, 28)), (0.65, (14, 38, 78)), (1, (6, 20, 45))])
    for _ in range(140):
        x, y = rng.randint(0, w), rng.randint(0, int(h * 0.62))
        b = rng.randint(120, 255)
        pygame.draw.circle(surf, (b, b, b), (x, y), rng.choice((1, 1, 1, 2)))
    horizonte = int(h * 0.66)
    _brilho(surf, (w // 2, horizonte), int(w * 0.38), (255, 120, 50), 110)
    mar = _gradiente(w, h - horizonte, [(0, (30, 60, 100)), (1, (4, 14, 34))])
    surf.blit(mar, (0, horizonte))
    for _ in range(90):
        x = rng.randint(0, w)
        y = rng.randint(horizonte + 4, h)
        comp = rng.randint(20, 90) * (0.5 + (y - horizonte) / (h - horizonte))
        pygame.draw.line(surf, (70, 110, 160), (x, y), (x + int(comp), y), 1)
    return surf


def _cenario_caatinga(w, h, rng):
    """Pôr do sol seco, chão rachado e mandacarus."""
    surf = _gradiente(w, h, [(0, (90, 30, 55)), (0.45, (230, 110, 50)), (0.72, (255, 200, 95)), (1, (255, 200, 95))])
    horizonte = int(h * 0.72)
    _brilho(surf, (int(w * 0.68), horizonte - 20), int(w * 0.42), (255, 230, 150), 150)
    pygame.draw.circle(surf, (255, 240, 190), (int(w * 0.68), horizonte - 20), int(h * 0.09))
    pygame.draw.rect(surf, (74, 38, 24), (0, horizonte, w, h - horizonte))
    _colinas(surf, horizonte - 6, 10, 0.006, 1.0, (92, 46, 28))
    pygame.draw.rect(surf, (74, 38, 24), (0, horizonte + 4, w, h - horizonte))
    for _ in range(55):  # rachaduras
        x, y = rng.randint(0, w), rng.randint(horizonte + 10, h)
        pts = [(x, y)]
        for _ in range(rng.randint(3, 6)):
            x += rng.randint(-26, 26)
            y += rng.randint(-8, 14)
            pts.append((x, y))
        pygame.draw.lines(surf, (40, 20, 12), False, pts, 1)
    for _ in range(9):
        _cacto(surf, rng.randint(20, w - 20), horizonte + rng.randint(2, int(h * 0.22)),
               rng.randint(int(h * 0.12), int(h * 0.3)), (34, 16, 12))
    return surf


def _cenario_pampa(w, h, rng):
    """Céu de tempestade, chuva forte e campo alagando."""
    surf = _gradiente(w, h, [(0, (28, 36, 54)), (0.6, (78, 96, 120)), (1, (96, 116, 138))])
    nuvens = pygame.Surface((w, h), pygame.SRCALPHA)
    for _ in range(26):
        cx, cy = rng.randint(-40, w + 40), rng.randint(0, int(h * 0.32))
        for _ in range(7):
            pygame.draw.ellipse(nuvens, (40, 48, 66, 95),
                                (cx + rng.randint(-90, 90), cy + rng.randint(-20, 20),
                                 rng.randint(120, 260), rng.randint(40, 90)))
    surf.blit(nuvens, (0, 0))
    _colinas(surf, int(h * 0.68), 16, 0.004, 0.5, (40, 78, 62))
    _colinas(surf, int(h * 0.78), 12, 0.006, 2.0, (28, 60, 50))
    agua = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(agua, (70, 110, 150, 150), (0, int(h * 0.88), w, h))
    surf.blit(agua, (0, 0))
    chuva = pygame.Surface((w, h), pygame.SRCALPHA)
    for _ in range(320):
        x, y, c = rng.randint(0, w), rng.randint(0, h), rng.randint(14, 30)
        pygame.draw.line(chuva, (200, 220, 245, rng.randint(40, 115)), (x, y), (x - c // 3, y + c), 1)
    surf.blit(chuva, (0, 0))
    return surf


def _cenario_amazonia(w, h, rng):
    """Floresta densa em camadas, com névoa e luz entre as copas."""
    surf = _gradiente(w, h, [(0, (8, 34, 32)), (0.55, (34, 100, 66)), (1, (14, 52, 36))])
    _brilho(surf, (int(w * 0.3), int(h * 0.2)), int(w * 0.4), (200, 255, 170), 90)
    camadas = [((24, 80, 56), 0.66, 0.2), ((16, 62, 44), 0.78, 0.26), ((8, 40, 30), 0.92, 0.32)]
    for cor, y_rel, h_rel in camadas:
        base = int(h * y_rel)
        x = rng.randint(-10, 30)
        while x < w + 30:
            _arvore(surf, x, base + rng.randint(-6, 6), int(h * h_rel * rng.uniform(0.7, 1.2)), cor, rng)
            x += rng.randint(28, 60)
        pygame.draw.rect(surf, cor, (0, base, w, h - base))
    nevoa = pygame.Surface((w, h), pygame.SRCALPHA)
    for _ in range(40):
        pygame.draw.ellipse(nevoa, (210, 240, 220, 9),
                            (rng.randint(-150, w), rng.randint(int(h * 0.5), int(h * 0.9)),
                             rng.randint(300, 700), rng.randint(30, 70)))
    surf.blit(nevoa, (0, 0))
    return surf


def _gerar_fundo(bioma, tamanho):
    """Gera (uma única vez) o cenário do bioma. bioma=None -> oceano."""
    w, h = tamanho
    rng = random.Random(7)
    if bioma == "CAATINGA":
        return _cenario_caatinga(w, h, rng)
    if bioma == "PAMPA":
        return _cenario_pampa(w, h, rng)
    if bioma == "AMAZÔNIA":
        return _cenario_amazonia(w, h, rng)
    return _cenario_neutro(w, h, rng)


def _criar_fonte(tamanho, negrito=True):
    if os.path.exists(FONTE_ARQUIVO):
        try:
            return pygame.font.Font(FONTE_ARQUIVO, tamanho)
        except (pygame.error, OSError) as erro:
            print(f"[introducao] fonte '{FONTE_ARQUIVO}' inválida: {erro}")
    # negrito=True ajuda a deixar a fonte do sistema mais grossa caso não tenha o .ttf
    return pygame.font.SysFont(FONTES_SISTEMA, tamanho, bold=negrito)


def _tocar_musica():
    try:
        pygame.mixer.music.load(MUSICA_INTRO)
        pygame.mixer.music.set_volume(VOLUME_MUSICA)
        pygame.mixer.music.play(-1, fade_ms=2000)
    except (pygame.error, FileNotFoundError) as erro:
        print(f"[introducao] sem música: {erro}")


def _carregar_som(caminho, volume):
    try:
        som = pygame.mixer.Sound(caminho)
        som.set_volume(volume)
        return som
    except (pygame.error, FileNotFoundError) as erro:
        print(f"[introducao] sem som '{os.path.basename(caminho)}': {erro}")
        return None


def executar_introducao(tela, fundo_path=FUNDO_PADRAO):
    """Mostra a introdução. Retorna quando terminar ou for pulada."""
    relogio = pygame.time.Clock()
    largura, altura = tela.get_size()
    tamanho_fundo = (largura + MARGEM_FUNDO * 2, altura + MARGEM_FUNDO * 2)

    # Fonte pixel padronizada com o menu, aumentada proporcionalmente à tela
    fator = max(1.0, min(largura / 960, altura / 540))
    escala_texto = max(3, round(3 * fator))
    escala_bioma = max(5, round(5 * fator))
    escala_dica = max(2, round(1.8 * fator))

    # cenários desenhados pelo código (gerados uma vez, antes de começar)
    fundo_padrao = _gerar_fundo(None, tamanho_fundo)
    fundos_bioma = {nome: _gerar_fundo(nome, tamanho_fundo) for nome in CORES_BIOMA}

    # opcional: imagens de arquivo substituem os cenários gerados
    if USAR_IMAGENS:
        fundo_padrao = _carregar_fundo(fundo_path, tamanho_fundo) or fundo_padrao
        for nome, caminho in FUNDOS_BIOMA.items():
            img = _carregar_fundo(caminho, tamanho_fundo, avisar=False)
            if img:
                fundos_bioma[nome] = img

    escurecer = pygame.Surface((largura, altura))
    escurecer.fill((0, 0, 0))
    escurecer.set_alpha(ESCURECIMENTO)

    dica = telas.renderizar_texto(
        "ESPAÇO para continuar  |  ESC para pular", escala_dica, (220, 220, 220), (30, 30, 40)
    )

    particulas = [Particula(largura, altura) for _ in range(QTD_PARTICULAS)]
    som_slide = _carregar_som(SOM_SLIDE, VOLUME_SOM_SLIDE)
    _tocar_musica()

    try:
        for texto, bioma in SLIDES:
            if som_slide:
                som_slide.play()

            fundo = fundos_bioma.get(bioma) or fundo_padrao
            cor_bioma = CORES_BIOMA.get(bioma, COR_PADRAO)
            tremer = bioma in BIOMAS_COM_TREMOR

            linhas = _quebrar_linhas(texto, escala_texto, largura - 140)
            total_letras = sum(len(l) for l in linhas)

            titulo = None
            if bioma:
                cor_sombra_titulo = (195, 75, 15) if bioma == "CAATINGA" else _escurecer_cor(cor_bioma, 0.45)
                titulo = telas.renderizar_texto(
                    bioma, escala_bioma, cor_bioma, cor_sombra_titulo
                ).copy()

            alpha = 0
            estado = "entrada"  # entrada -> espera -> saida
            inicio_slide = pygame.time.get_ticks()
            inicio_espera = 0

            while True:
                agora = pygame.time.get_ticks()

                for evento in pygame.event.get():
                    if evento.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()

                    avancar = False
                    if evento.type == pygame.KEYDOWN:
                        if evento.key == pygame.K_ESCAPE:
                            return
                        if evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                            avancar = True
                    elif evento.type == pygame.MOUSEBUTTONDOWN:
                        avancar = True

                    if avancar:
                        if estado == "entrada":
                            # completa o texto na hora
                            alpha = 255
                            inicio_slide = agora - total_letras * MS_POR_LETRA
                            estado = "espera"
                            inicio_espera = agora
                        elif estado == "espera":
                            estado = "saida"

                letras = int((agora - inicio_slide) / MS_POR_LETRA)

                if estado == "entrada":
                    alpha = min(255, alpha + VELOCIDADE_FADE)
                    if alpha >= 255 and letras >= total_letras:
                        estado = "espera"
                        inicio_espera = agora
                elif estado == "espera":
                    if agora - inicio_espera > TEMPO_AUTOMATICO:
                        estado = "saida"
                elif estado == "saida":
                    alpha -= VELOCIDADE_FADE
                    if alpha <= 0:
                        break

                # ---------------- Desenho ----------------
                dx = random.randint(-INTENSIDADE_TREMOR, INTENSIDADE_TREMOR) if tremer else 0
                dy = random.randint(-INTENSIDADE_TREMOR, INTENSIDADE_TREMOR) if tremer else 0

                if fundo:
                    tela.blit(fundo, (-MARGEM_FUNDO + dx, -MARGEM_FUNDO + dy))
                else:
                    tela.fill((0, 0, 0))
                tela.blit(escurecer, (0, 0))

                for p in particulas:
                    p.atualizar()
                    p.desenhar(tela, cor_bioma)

                espaco_linha = round(14 * escala_texto)
                altura_texto = len(linhas) * espaco_linha
                y = altura // 2 - altura_texto // 2 + (round(30 * fator) if titulo else 0)

                if titulo:
                    titulo.set_alpha(alpha)
                    titulo_y = y - titulo.get_height() - round(24 * fator)
                    tela.blit(titulo, (largura // 2 - titulo.get_width() // 2, titulo_y))
                    linha_deco = pygame.Surface((titulo.get_width() + 40, max(4, round(4 * fator))))
                    linha_deco.fill(cor_bioma)
                    linha_deco.set_alpha(alpha)
                    tela.blit(linha_deco, (largura // 2 - linha_deco.get_width() // 2, y - round(18 * fator)))

                # máquina de escrever: texto BRANCO com sombra escura
                restante = letras
                for i, linha_txt in enumerate(linhas):
                    parte = linha_txt[:max(0, restante)]
                    restante -= len(linha_txt)
                    if not parte:
                        continue
                    s = telas.renderizar_texto(
                        parte, escala_texto, (255, 255, 255), (40, 55, 85)
                    ).copy()
                    s.set_alpha(alpha)
                    x = largura // 2 - telas.largura_texto(linha_txt, escala_texto) // 2
                    tela.blit(s, (x, y + i * espaco_linha))

                tela.blit(dica, (largura // 2 - dica.get_width() // 2, altura - dica.get_height() - round(16 * fator)))

                pygame.display.flip()
                relogio.tick(60)
    finally:
        # roda tanto no fim normal quanto ao apertar ESC
        if pygame.mixer.get_init():
            pygame.mixer.music.fadeout(800)