import pygame

# o jogo todo roda em 960x540 aí dps só amplia pra tela
larguraTela = 960
alturaTela = 540
quadrosPorSegundo = 60
iniciarTelaCheia = True

gravidade = 0.6
velocidadeMaximaQueda = 12
velocidadeCorrida = 5.5         #padrão (correndo)
velocidadeAndar = 3.8           #andando
velocidadeAgachado = 2.8        #agachado
velocidadePulo = -10.5

# hitbox (largura, altura)
tamanhoJogadorEmPe = (30, 68)
tamanhoJogadorAgachado = (30, 60)

# sprites recortados de personagem.png em grade 64x64 (pé em y=60, centro em x=32)
escalaSprite = 1.5
tamanhoSprite = 64
ancoraSprite = (32, 60)

# teclas (se quiser mudar alguma é só mexer aq)
controles = {
    "esquerda": (pygame.K_LEFT, pygame.K_a),
    "direita": (pygame.K_RIGHT, pygame.K_d),
    "pular": (pygame.K_SPACE, pygame.K_UP, pygame.K_w),
    "agachar": (pygame.K_DOWN, pygame.K_s),
    "andar": (),
    "usarCantil": (pygame.K_LSHIFT, pygame.K_RSHIFT),
    "olharCima": (pygame.K_q,),
    "olharBaixo": (pygame.K_x,),
    "telaCheia": (pygame.K_F11,),
    "sair": (pygame.K_ESCAPE,),
    "confirmar": (pygame.K_RETURN, pygame.K_KP_ENTER),   # tela inicial
    "proximaFase": (pygame.K_n,),                        # atalho pra testar as fases
}


def teclaPressionada(teclas, acao):
    """ve se alguma das teclas dessa ação ta apertada"""
    return any(teclas[tecla] for tecla in controles[acao])