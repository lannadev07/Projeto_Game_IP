import math
import random

import pygame

from codigo.telas import interface as telas
from codigo.coletaveis import Particula, TextoFlutuante
from codigo.configuracoes import alturaTela, larguraTela


def _gradeParaSurface(grade, paleta, larguraFinal, alturaFinal):
    base = pygame.Surface((len(grade[0]), len(grade)), pygame.SRCALPHA)
    for y, linha in enumerate(grade):
        for x, ch in enumerate(linha):
            if ch != ".":
                base.set_at((x, y), paleta[ch])
    return pygame.transform.scale(base, (max(1, larguraFinal), max(1, alturaFinal)))


def _criarQuadrosBolaFogo(escala):
    """3 quadros em pixel art para as bolas de fogo da chuva."""
    paleta = {
        "k": (44, 14, 10),
        "r": (222, 54, 20),
        "o": (255, 138, 28),
        "y": (255, 214, 68),
        "w": (255, 248, 185),
    }
    q1 = [
        "....r.....",
        "...or.....",
        "..roor....",
        "..koook...",
        ".kroyork..",
        ".koywyok..",
        "kroywwyork",
        "kroywwyork",
        ".kroyyork.",
        ".koorrook.",
        "..kkkkkk..",
    ]
    q2 = [
        ".....r....",
        "....ro....",
        "...roor...",
        "..koook...",
        ".kroyork..",
        ".koywyok..",
        "kroywwyork",
        "kroywwyork",
        ".kroyyork.",
        ".krroorok.",
        "..kkkkkk..",
    ]
    q3 = [
        "...r......",
        "...ro.....",
        "..roor....",
        "..koook...",
        ".kroyork..",
        ".koywyok..",
        "kroywwyork",
        "kroywwyork",
        ".kroyyork.",
        ".koorrrok.",
        "..kkkkkk..",
    ]
    w = round(26 * escala)
    h = round(30 * escala)
    return [_gradeParaSurface(q, paleta, w, h) for q in (q1, q2, q3)]


def _criarSpritesTupaAcu(escala):
    """Constrói o sprite em pixel art do Tupã-Açu baseado no personagem de plantas do menu:
    galhadas de madeira, cabelo e barba de folhas densas, rosto terroso e mãos de galhos."""
    wPx, hPx = 56, 60
    corpoNormal = pygame.Surface((wPx, hPx), pygame.SRCALPHA)
    corpoAtaque = pygame.Surface((wPx, hPx), pygame.SRCALPHA)

    k = (24, 18, 14)          # contorno escuro
    madEsc = (84, 50, 26)     # madeira escura (galhadas)
    madMed = (132, 84, 46)    # madeira média
    madCla = (168, 114, 68)   # brilho madeira
    peleEsc = (166, 108, 68)  # sombra rosto
    pele = (206, 146, 98)     # pele terrosa do rosto
    peleCla = (228, 174, 126)
    folhaEsc = (20, 74, 34)
    folhaSom = (34, 114, 48)
    folha = (56, 158, 62)
    folhaCla = (122, 206, 78)
    olhoCalmo = (34, 24, 18)
    olhoFogo = (255, 205, 55)
    olhoBrilho = (255, 248, 185)

    def desenharCorpo(surf, atacando=False):
        cx = wPx // 2

        # 1. Galhadas de madeira ramificadas no topo da cabeça
        galhos = [
            ((cx - 10, 14), (cx - 19, 6), 3),
            ((cx - 16, 9), (cx - 22, 3), 2),
            ((cx - 14, 10), (cx - 13, 2), 2),
            ((cx + 10, 14), (cx + 19, 6), 3),
            ((cx + 16, 9), (cx + 22, 3), 2),
            ((cx + 14, 10), (cx + 13, 2), 2),
        ]
        for p0, p1, esp in galhos:
            pygame.draw.line(surf, k, p0, p1, esp + 2)
        for p0, p1, esp in galhos:
            pygame.draw.line(surf, madMed, p0, p1, esp)
            pygame.draw.line(surf, madCla, p0, ((p0[0] + p1[0]) // 2, (p0[1] + p1[1]) // 2), max(1, esp - 1))

        # Folhinhas penduradas das galhadas
        for fx, fy in ((cx - 21, 9), (cx - 12, 6), (cx + 20, 9), (cx + 12, 6)):
            surf.set_at((fx, fy), folha)
            surf.set_at((fx, fy + 1), folhaCla)

        # 2. Manto/ombros frondosos de folhas
        ombros = [
            (cx - 16, 40, 12, 11),
            (cx + 16, 40, 12, 11),
            (cx - 8, 43, 14, 12),
            (cx + 8, 43, 14, 12),
            (cx, 45, 16, 12),
        ]
        for ox, oy, rx, ry in ombros:
            pygame.draw.ellipse(surf, k, (ox - rx - 1, oy - ry - 1, rx * 2 + 2, ry * 2 + 2))
        for ox, oy, rx, ry in ombros:
            pygame.draw.ellipse(surf, folhaEsc, (ox - rx, oy - ry, rx * 2, ry * 2))
            pygame.draw.ellipse(surf, folhaSom, (ox - rx + 1, oy - ry + 1, rx * 2 - 2, ry * 2 - 3))
            pygame.draw.ellipse(surf, folha, (ox - rx + 2, oy - ry + 2, max(4, rx * 2 - 5), max(4, ry * 2 - 6)))

        # 3. Cabelo/coroa de folhas no topo da cabeça
        coroa = [
            (cx - 9, 14, 8, 7),
            (cx + 9, 14, 8, 7),
            (cx, 11, 10, 8),
        ]
        for kx, ky, rx, ry in coroa:
            pygame.draw.ellipse(surf, k, (kx - rx - 1, ky - ry - 1, rx * 2 + 2, ry * 2 + 2))
        for kx, ky, rx, ry in coroa:
            pygame.draw.ellipse(surf, folhaSom, (kx - rx, ky - ry, rx * 2, ry * 2))
            pygame.draw.ellipse(surf, folha, (kx - rx + 1, ky - ry + 1, rx * 2 - 3, ry * 2 - 3))
            pygame.draw.ellipse(surf, folhaCla, (kx - rx // 2, ky - ry + 2, max(3, rx), max(2, ry // 2)))

        # 4. Rosto terroso
        pygame.draw.rect(surf, k, (cx - 9, 15, 18, 15), border_radius=4)
        pygame.draw.rect(surf, pele, (cx - 8, 16, 16, 13), border_radius=3)
        pygame.draw.rect(surf, peleCla, (cx - 6, 17, 12, 4))
        pygame.draw.rect(surf, peleEsc, (cx - 8, 25, 16, 4))

        # Sobrancelhas marcantes e olhos
        pygame.draw.line(surf, k, (cx - 6, 19), (cx - 2, 20), 2)
        pygame.draw.line(surf, k, (cx + 6, 19), (cx + 2, 20), 2)
        if atacando:
            pygame.draw.rect(surf, olhoFogo, (cx - 6, 21, 3, 2))
            pygame.draw.rect(surf, olhoFogo, (cx + 3, 21, 3, 2))
            surf.set_at((cx - 5, 21), olhoBrilho)
            surf.set_at((cx + 4, 21), olhoBrilho)
        else:
            pygame.draw.rect(surf, olhoCalmo, (cx - 6, 21, 3, 2))
            pygame.draw.rect(surf, olhoCalmo, (cx + 3, 21, 3, 2))

        # 5. Grande barba de folhas em camadas (característica marcante do menu)
        barba = [
            (cx - 10, 32, 7, 8),
            (cx + 10, 32, 7, 8),
            (cx - 5, 34, 7, 9),
            (cx + 5, 34, 7, 9),
            (cx, 35, 8, 10),
            (cx, 29, 9, 5),
        ]
        for bx, by, rx, ry in barba:
            pygame.draw.ellipse(surf, k, (bx - rx - 1, by - ry - 1, rx * 2 + 2, ry * 2 + 2))
        for bx, by, rx, ry in barba:
            pygame.draw.ellipse(surf, folhaEsc, (bx - rx, by - ry, rx * 2, ry * 2))
            pygame.draw.ellipse(surf, folha, (bx - rx + 1, by - ry + 1, rx * 2 - 2, max(3, ry * 2 - 3)))
            pygame.draw.ellipse(surf, folhaCla, (bx - rx // 2, by - ry + 2, max(3, rx - 1), max(2, ry // 2)))

    desenharCorpo(corpoNormal, atacando=False)
    desenharCorpo(corpoAtaque, atacando=True)

    # Mão grande de madeira/galhos (esquerda, espelhada para direita)
    mao = pygame.Surface((20, 22), pygame.SRCALPHA)
    # Palma
    pygame.draw.ellipse(mao, k, (4, 8, 12, 12))
    pygame.draw.ellipse(mao, madMed, (5, 9, 10, 10))
    pygame.draw.ellipse(mao, madCla, (6, 10, 6, 6))
    # 4 dedos retorcidos de galho
    for (fx0, fy0), (fx1, fy1) in (((6, 11), (2, 4)), ((9, 10), (7, 2)), ((12, 10), (13, 2)), ((14, 12), (18, 6))):
        pygame.draw.line(mao, k, (fx0, fy0), (fx1, fy1), 4)
        pygame.draw.line(mao, madMed, (fx0, fy0), (fx1, fy1), 2)
    # Folhinha na base do pulso
    pygame.draw.ellipse(mao, folha, (2, 15, 5, 3))

    escalaBoss = 2.7 * escala
    tamCorpo = (max(1, round(wPx * escalaBoss)), max(1, round(hPx * escalaBoss)))
    tamMao = (max(1, round(20 * escalaBoss)), max(1, round(22 * escalaBoss)))

    return {
        "normal": pygame.transform.scale(corpoNormal, tamCorpo),
        "ataque": pygame.transform.scale(corpoAtaque, tamCorpo),
        "maoEsq": pygame.transform.scale(mao, tamMao),
        "maoDir": pygame.transform.scale(pygame.transform.flip(mao, True, False), tamMao),
    }


class ChuvaBolasFogo:
    """Chuva contínua de bolas de fogo em pixel art após apagar os 15 fogos."""

    def __init__(self):
        self.bolas = []
        self._timer = 0.0
        self._escalaCache = None
        self._quadros = []

    def atualizar(self, dt, cameraX, jogador, efeitosGrupo, intensidadeExtra=False):
        intervalo = 0.28 if intensidadeExtra else 0.45
        self._timer += dt
        if self._timer >= intervalo:
            self._timer = 0.0
            spawnX = cameraX + random.uniform(20, larguraTela - 20)
            vx = random.uniform(-45, 45)
            vy = random.uniform(250, 340)
            self.bolas.append({
                "x": spawnX,
                "y": -28.0,
                "vx": vx,
                "vy": vy,
                "rect": pygame.Rect(round(spawnX - 10), -28, 20, 24),
                "fase": random.uniform(0, 6.28),
            })

        vivas = []
        for b in self.bolas:
            b["x"] += b["vx"] * dt
            b["y"] += b["vy"] * dt
            b["fase"] += dt * 10.0
            b["rect"].center = (round(b["x"]), round(b["y"]))

            if b["rect"].colliderect(jogador.rect):
                jogador.sofrerDano(20.0)
                for _ in range(10):
                    efeitosGrupo.add(Particula(b["rect"].center, (255, 130, 35)))
                continue

            if b["y"] >= 500:
                for _ in range(6):
                    efeitosGrupo.add(Particula((b["x"], 496), (255, 150, 40)))
                continue

            vivas.append(b)
        self.bolas = vivas

    def desenhar(self, superficie, escala, deslocamento, cameraX):
        if escala != self._escalaCache:
            self._escalaCache = escala
            self._quadros = _criarQuadrosBolaFogo(escala)

        deslocX, deslocY = deslocamento
        for b in self.bolas:
            bx = b["x"] - cameraX
            if bx < -40 or bx > larguraTela + 40:
                continue
            img = self._quadros[int(b["fase"]) % len(self._quadros)]
            px = deslocX + round(bx * escala) - img.get_width() // 2
            py = deslocY + round(b["y"] * escala) - img.get_height() // 2
            superficie.blit(img, (px, py))


class TupaAcu:
    """Final Boss Tupã-Açu: surge após apagar os 15 fogos, com animações de levitação,
    mãos de galhos invocando a chuva de bolas de fogo e barra de vida."""

    def __init__(self, xInicial):
        self.vidaMax = 150.0
        self.vida = 150.0
        self.derrotado = False
        self.x = float(xInicial)
        self.y = 520.0
        self.yAlvo = 310.0
        self.rect = pygame.Rect(round(self.x - 52), round(self.y - 60), 104, 128)
        self.tempo = 0.0
        self.surgindo = True
        self.invocando = False
        self._timerAtaque = 1.6
        self._timerHit = 0.0
        self.direcao = -1
        self._escalaCache = None
        self._sprites = None

    def sofrerDano(self, quantidade, efeitosGrupo):
        if self.derrotado:
            return False
        self.vida = max(0.0, self.vida - quantidade)
        self._timerHit = 0.34
        for _ in range(12):
            efeitosGrupo.add(Particula(self.rect.center, (120, 225, 255)))
        for _ in range(6):
            efeitosGrupo.add(Particula(self.rect.center, (122, 206, 78)))
        efeitosGrupo.add(TextoFlutuante((self.rect.centerx, self.rect.top - 12), f"-{round(quantidade)}", (160, 240, 255)))
        if self.vida <= 0:
            self.derrotado = True
            efeitosGrupo.add(TextoFlutuante((self.rect.centerx, self.rect.top - 30), "Tupã-Açu vencido!", (255, 230, 90)))
        return True

    def atualizar(self, dt, jogador, cameraX):
        if self.derrotado:
            return False

        self.tempo += dt
        if self._timerHit > 0:
            self._timerHit = max(0.0, self._timerHit - dt)

        # Entrada triunfal subindo do solo
        if self.surgindo:
            self.y += (self.yAlvo - self.y) * min(1.0, dt * 2.8)
            if abs(self.y - self.yAlvo) < 4.0:
                self.y = self.yAlvo
                self.surgindo = False
        else:
            # Paira na arena acompanhando a câmera sem sair de vista
            alvoX = cameraX + larguraTela - 175
            self.x += (alvoX - self.x) * min(1.0, dt * 1.6)
            self.y = self.yAlvo + math.sin(self.tempo * 2.4) * 14.0

        self.direcao = -1 if jogador.rect.centerx < self.x else 1
        self.rect.center = (round(self.x), round(self.y))

        # Ciclo de invocação da chuva de fogo
        self._timerAtaque -= dt
        if self._timerAtaque <= 0:
            self.invocando = not self.invocando
            self._timerAtaque = 1.4 if self.invocando else 2.2

        return self.invocando

    def desenhar(self, superficie, escala, deslocamento, cameraX):
        if self.derrotado:
            return
        if escala != self._escalaCache:
            self._escalaCache = escala
            self._sprites = _criarSpritesTupaAcu(escala)

        deslocX, deslocY = deslocamento
        xTela = self.x - cameraX
        if xTela < -220 or xTela > larguraTela + 220:
            return

        # Aura mística verde-esmeralda pulsante atrás do boss
        tremorX = round(math.sin(self._timerHit * 65.0) * 8.0 * (self._timerHit / 0.34)) if self._timerHit > 0 else 0
        tremorY = round(math.cos(self._timerHit * 52.0) * 4.0 * (self._timerHit / 0.34)) if self._timerHit > 0 else 0
        cx = deslocX + round((xTela + tremorX) * escala)
        cy = deslocY + round((self.y + tremorY) * escala)
        raioAura = max(10, round((68 + math.sin(self.tempo * 4.0) * 6) * escala))
        aura = pygame.Surface((raioAura * 2, raioAura * 2), pygame.SRCALPHA)
        corAura = (120, 220, 255, 75) if self._timerHit > 0 else ((255, 130, 50, 55) if self.invocando else (90, 220, 100, 50))
        pygame.draw.circle(aura, corAura, (raioAura, raioAura), raioAura)
        superficie.blit(aura, (cx - raioAura, cy - raioAura))

        corpo = self._sprites["ataque"] if self.invocando else self._sprites["normal"]
        if self.direcao > 0:
            corpo = pygame.transform.flip(corpo, True, False)

        # Flash intenso branco/ciano ao sofrer dano
        if self._timerHit > 0 and int(self._timerHit * 28) % 2 == 0:
            corpo = corpo.copy()
            corpo.fill((215, 245, 255, 180), special_flags=pygame.BLEND_RGBA_ADD)

        superficie.blit(corpo, corpo.get_rect(center=(cx, cy)))

        # Onda de impacto ao receber água
        if self._timerHit > 0.04:
            prog = 1.0 - (self._timerHit / 0.34)
            raioOnda = max(8, round((30 + prog * 72) * escala))
            pygame.draw.circle(superficie, (190, 245, 255), (cx, cy), raioOnda, max(1, round(3 * escala)))

        # Mãos grandes de galhos animadas nas laterais
        elevacao = -22.0 if self.invocando else 0.0
        oscEsq = math.sin(self.tempo * 3.4) * 9.0 + elevacao
        oscDir = math.cos(self.tempo * 3.4) * 9.0 + elevacao
        maoEsq = self._sprites["maoEsq"]
        maoDir = self._sprites["maoDir"]
        if self._timerHit > 0 and int(self._timerHit * 28) % 2 == 0:
            maoEsq = maoEsq.copy()
            maoEsq.fill((215, 245, 255, 160), special_flags=pygame.BLEND_RGBA_ADD)
            maoDir = maoDir.copy()
            maoDir.fill((215, 245, 255, 160), special_flags=pygame.BLEND_RGBA_ADD)
        superficie.blit(maoEsq, maoEsq.get_rect(center=(cx - round(78 * escala), cy + round((10 + oscEsq) * escala))))
        superficie.blit(maoDir, maoDir.get_rect(center=(cx + round(78 * escala), cy + round((10 + oscDir) * escala))))

        # Barra de vida do Tupã-Açu centralizada na base da tela
        self._desenharBarraBoss(superficie, escala, deslocamento)

    def _desenharBarraBoss(self, superficie, escala, deslocamento):
        hud = pygame.Surface((260, 42), pygame.SRCALPHA)
        telas.texto(hud, "TUPA-ACU", 130, 2, 2, (255, 220, 120), alinhar="centro")
        telas._barra(hud, 46, 18, self.vida / self.vidaMax,
                     (214, 52, 62), (250, 134, 138), (150, 24, 40),
                     self.vida < self.vidaMax * 0.25, pygame.time.get_ticks())
        if self._timerHit > 0 and int(self._timerHit * 28) % 2 == 0:
            hud.fill((255, 255, 255), (46, 18, 168, 3))
        tam = (round(hud.get_width() * escala), round(hud.get_height() * escala))
        posX = deslocamento[0] + round((larguraTela / 2 - hud.get_width() / 2) * escala)
        posY = deslocamento[1] + round((alturaTela - hud.get_height() - 12) * escala)
        superficie.blit(pygame.transform.scale(hud, tam), (posX, posY))


def desenharAvisoBoss(superficie, escala, deslocamento, tempoDecorrido, duracao=1.5):
    """Exibe o aviso 'Tupã-Açu Surgiu!' no mesmo design pixel art do Game Over."""
    if tempoDecorrido < 0 or tempoDecorrido >= duracao:
        return

    telaAviso = pygame.Surface((800, 450), pygame.SRCALPHA)
    telaAviso.fill((70, 0, 8, 110))
    for y in range(0, 450, 4):
        telaAviso.fill((0, 0, 0, 40), (0, y, 800, 2))

    cx = 400
    w, h = 600, 170
    px, py = cx - w // 2, 225 - h // 2

    telaAviso.fill((16, 14, 24), (px - 4, py - 4, w + 8, h + 8))
    telaAviso.fill((214, 52, 62), (px - 2, py - 2, w + 4, h + 4))
    telaAviso.fill((8, 8, 24, 224), (px, py, w, h))

    t = round(tempoDecorrido * 60)
    balanco = round(math.sin(t * 0.08) * 2) * 2
    tremor = (t % 4 - 2) * 2 if t < 20 else 0
    telas.texto(telaAviso, "TUPÃ-AÇU SURGIU!", cx + tremor, py + 32 + balanco, 5,
                (236, 64, 64), (110, 10, 20), (40, 0, 8), "centro")
    telas.texto(telaAviso, "DERROTE-O JOGANDO ÁGUA!", cx, py + 114, 3,
                (255, 220, 120), alinhar="centro")

    # Desaparece suavemente nos últimos 0.35s
    if tempoDecorrido > duracao - 0.35:
        alfa = max(0, round(255 * (duracao - tempoDecorrido) / 0.35))
        telaAviso.set_alpha(alfa)

    tamanhoFinal = (round(larguraTela * escala), round(450 * 1.2 * escala))
    superficie.blit(pygame.transform.scale(telaAviso, tamanhoFinal), deslocamento)
