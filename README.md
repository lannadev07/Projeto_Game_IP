# Projeto_Game_IP
## Repositório destinado a organização e documentação do nosso projeto em Introdução a Programação - UFPE.



<img width="2172" height="724" alt="image" src="https://github.com/user-attachments/assets/1bebe587-5a46-4f7e-a374-02f4f78b2bd9" />

# ElÑigma

ElNigma é um jogo de plataforma 2D em Python, feito como projeto da disciplina de Introdução à Programação da UFPE. O jogador percorre três biomas brasileiros, da Caatinga à Amazônia, enfrentando o clima extremo provocado pelo El Niño e, no final, o chefe Tupã-Açu.

**Integrantes:** Lanna Marculino, Pierre Davi, Mayadni Neves, Isabela Vitória, Paula Ramos e Ana Ribeiro.

## Visão Geral

O jogo mistura exploração, sobrevivência e ação. Cada fase mostra um dos efeitos do desequilíbrio climático em um bioma diferente: falta d'água, chuvas torrenciais e queimadas.

## A História

Há milênios, o clima do Brasil respirava em harmonia graças a Tupã-Açu, uma entidade mítica nascida das correntes de vento, das águas dos rios e do pulso das florestas. Guardião silencioso do equilíbrio atmosférico, ele mantinha as chuvas no tempo certo e o calor na medida exata.

Contudo, o avanço implacável do desmatamento, a fumaça das queimadas e a poluição sufocaram os céus. Envenenado pelos gases que adoecem a Terra, Tupã-Açu perdeu a razão. Seu sofrimento transformou-se em fúria descontrolada: secas devastadoras, tempestades violentas e incêndios passaram a varrer o país. Nas cidades e vilarejos, o medo cegou a população, que passou a vê-lo apenas como um monstro implacável a ser temido.

Longe dali, no coração ressequido do sertão nordestino, um policial florestal enxergava a verdade por trás do caos. Ao observar o solo rachado e os animais em fuga, ele compreendeu que Tupã-Açu não era o algoz, mas a maior vítima da ganância humana. Guiado por uma antiga lenda indígena, o guarda decidiu abandonar seu posto e partir em uma jornada rumo ao Norte para encontrar o **Cajado da Restauração**, uma relíquia escondida nas profundezas da Amazônia, capaz de acalmar a mente atormentada do guardião.

## Ambientação

O jogo se passa em um Brasil atingido por secas, chuvas torrenciais, queimadas e enchentes. Cada bioma apresenta um desses problemas:

- **Caatinga:** calor, cactos, calangos e falta de água. O objetivo é se hidratar até 100% para liberar a saída.
- **Pampa:** chuvas intensas, lago que sobe e desce, troncos que afundam e árvores caídas. O personagem precisa nadar e controlar o oxigênio.
- **Amazônia:** árvores em chamas. O jogador apaga os focos com o cantil de água e enfrenta o chefe Tupã-Açu.

## Instruções

### Como executar o jogo

É necessário ter Python instalado no computador. O projeto foi testado com Python 3.14 e pygame-ce.

### Instalação das dependências

O jogo usa a biblioteca **pygame-ce**. No terminal, execute:

```bash
pip install pygame-ce
```

### Executando o jogo

Entre na pasta `elnigma` e execute o arquivo principal:

```bash
cd elnigma
python principal.py
```

A tela inicial abre com o botão **INICIAR** (ou Enter). Antes da primeira fase, uma introdução apresenta a história.

### Controles

| Ação | Teclas |
|---|---|
| Andar para a esquerda / direita | A / D ou ← / → |
| Andar devagar | Shift |
| Pular (na água: nadar) | Espaço, W ou ↑ |
| Agachar | S ou ↓ |
| Olhar para cima / para baixo | Q / X |
| Usar cantil de água (Amazônia) | Definida em `codigo/configuracoes.py` |
| Tela cheia | F11 |
| Próxima fase (teste) | N |
| Sair | Esc |

As teclas do jogo estão em `codigo/configuracoes.py`, onde podem ser alteradas.

### Objetivo

- **Caatinga:** colete as garrafas de água, chegue a 100% de hidratação e alcance a porta.
- **Pampa:** atravesse o mapa sem se afogar e sem cair nos buracos. O oxigênio diminui enquanto a cabeça está submersa.
- **Amazônia:** apague 10 focos de fogo com o cantil e enfrente o Tupã-Açu.

Se a vida chegar a zero, a fase recomeça.

## Arquitetura do Projeto

```
elnigma/
│
├── 📁 codigo/                       # Pacote com toda a lógica do jogo
│   ├── __init__.py
│   │
│   ├── 🎮 Núcleo
│   │   ├── jogo.py                  # Laço principal, troca de fases e menus
│   │   ├── fase.py                  # Fases: Caatinga, Pampa e Amazônia
│   │   ├── configuracoes.py         # Tamanho da tela, física e controles
│   │   ├── animacao.py              # Sprites animados do personagem
│   │   ├── audio.py                 # Efeitos sonoros e músicas
│   │   └── efeitos.py               # Efeitos visuais gerais
│   │
│   ├── 👤 Personagem e status
│   │   ├── jogador.py               # Movimento, pulo, nado e dano
│   │   ├── inventario.py            # Itens coletados
│   │   ├── sobrevivencia.py         # Hidratação da Caatinga
│   │   └── painel.py                # HUD: coletáveis, vida, oxigênio e telas
│   │
│   ├── 🌊 Pampa
│   │   ├── agua.py                  # Chuva, nível da água e oxigênio
│   │   ├── plataformas.py           # Troncos, solo encharcado, pisos falsos e árvores
│   │   └── perigos.py               # Perigos e obstáculos
│   │
│   ├── 🌵 Caatinga
│   │   ├── terreno_caatinga.py      # Chão, plataformas e calangos
│   │   └── efeitos_caatinga.py      # Cenário animado da Caatinga
│   │
│   ├── 🔥 Amazônia
│   │   ├── efeitos_amazonia.py      # Cenário, animais e entidades da Amazônia
│   │   └── boss_tupa.py             # Chefe Tupã-Açu e chuva de bolas de fogo
│   │
│   └── 🧩 Itens e menus
│       ├── coletaveis.py            # Água, açaí e kits de primeiros socorros
│       ├── tela_inicial.py          # Tela de título
│       ├── introducao.py            # Sequência de abertura da história
│       ├── menu_dev.py              # Menu para testar fases (ambiente de desenvolvimento)
│       └── teste_coletaveis.py      # Teste isolado dos coletáveis
│
├── 📁 recursos/                     # Imagens, fundos, terrenos e obstáculos
│   └── 📁 fundos/                   # Fundos de cada fase (ex.: fundo_pampa.png)
│
├── 📁 ferramentas/                  # Utilitários de desenvolvimento
│
└── principal.py                     # Ponto de entrada do jogo
```

## Galeria do Projeto

*Adicione aqui os prints das fases: Caatinga, Pampa e Amazônia, a tela inicial e o chefe.*

