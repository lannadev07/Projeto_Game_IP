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

## Instruções e Passo a Passo para Instalar, Compilar e Executar

### Pré-requisitos

- **Python 3** instalado no computador (o projeto foi testado com Python 3.14).
- **pip** (gerenciador de pacotes do Python).

### Passo 1: Acessar a pasta do projeto

```bash
cd Projeto_Game_IP
```

### Passo 2: (Opcional, recomendado) Criar e ativar um ambiente virtual

```bash
python3 -m venv .venv
source .venv/bin/activate        # No Linux/macOS
# .venv\Scripts\activate         # No Windows (PowerShell/CMD)
```

### Passo 3: Instalar a biblioteca utilizada (`pygame-ce`)

O jogo utiliza a biblioteca **pygame-ce** (Community Edition do Pygame). No terminal, execute:

```bash
pip install pygame-ce
```

*(Caso utilize o Pygame padrão em outro ambiente, o pacote equivalente é `pip install pygame`.)*

### Passo 4: Verificar / compilar os arquivos Python (bytecode)

Como Python é uma linguagem interpretada, a compilação para bytecode (`.pyc`) ocorre automaticamente na execução. Para validar previamente todos os arquivos do jogo sem erros de sintaxe e gerar o bytecode, execute:

```bash
python3 -m compileall elnigma
```

### Passo 5: Executar o jogo

A partir da raiz do projeto:

```bash
python3 elnigma/principal.py
```

Ou entrando diretamente na pasta `elnigma`:

```bash
cd elnigma
python3 principal.py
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

## Arquitetura do Projeto e Organização do Código

O projeto **ElÑigma** foi estruturado de forma modular, separando o ponto de entrada, o gerenciador principal do jogo, as configurações globais, as mecânicas compartilhadas, as interfaces/telas e os módulos específicos de cada bioma (Caatinga, Pampa e Amazônia).

```text
Projeto_Game_IP/
├── README.md
└── elnigma/
    ├── principal.py                  # Ponto de entrada da aplicação
    ├── ferramentas/                  # Scripts auxiliares de geração de arte
    │   ├── gerarFundo.py
    │   └── gerarSprites.py
    ├── recursos/                     # Assets visuais e sonoros (fundos, personagem, sons)
    └── codigo/
        ├── __init__.py
        ├── configuracoes.py          # Resolução, física base, sprites e mapeamento de teclas
        ├── jogo.py                   # Classe Jogo: loop principal, estados, transições e eventos
        ├── jogador.py                # Classe Jogador: física, colisão, energia, dano e animação
        ├── animacao.py               # Controle de quadros e passada de sprites
        ├── audio.py                  # Síntese procedural de efeitos sonoros e música
        ├── inventario.py             # Classe Inventario: contagem e consumo de coletáveis
        ├── coletaveis.py             # Itens coletáveis, partículas e textos flutuantes
        ├── introducao.py             # Sequência narrativa inicial com efeito máquina de escrever
        ├── menu_dev.py               # Atalho superior de menu (Tutorial, Voltar ao Menu e Área Dev)
        ├── fase.py                   # Orquestração das fases: FaseCaatinga, FasePampa e FaseAmazonia
        ├── telas/
        │   ├── interface.py          # Fonte pixel 5x7, barras, clima, meta e TelaFinal
        │   ├── hud.py                # Classe Painel: HUD em jogo, tela de derrota e tela de vitória final
        │   └── tela_inicial.py       # Classe TelaInicial: menu principal e janela de tutorial
        ├── caatinga/                 # Efeitos, terreno/calangos e sobrevivência (hidratação/calor)
        ├── pampa/                    # Água/chuva, efeitos de tempestade, perigos e plataformas móveis
        └── amazonia/                 # Cenário animado, perigos e chefe final Tupã-Açu
```

### Funcionamento da Arquitetura

1. **Inicialização e Loop Principal (`principal.py` e `codigo/jogo.py`):**
   - `principal.py` instancia `Jogo()` e chama `executar()`.
   - A classe `Jogo` centraliza o estado global (`"menu"` ou `"jogando"`), gerencia a janela em resolução lógica `960x540` com escalonamento dinâmico (`_atualizarAreaVisivel`), processa eventos (`_tratarEventos`), atualiza a lógica (`_atualizar`) e renderiza os elementos na ordem correta (`_desenhar`).
2. **Padrão Polimórfico das Fases (`codigo/fase.py`):**
   - As três fases (`FaseCaatinga`, `FasePampa` e `FaseAmazonia`) implementam uma interface comum com os métodos `atualizar(jogador)`, `desenhar(superficie, escala, deslocamento)`, `concluida(jogador)` e `irParaFim(jogador)`. Isso permite que `Jogo` avance da Caatinga para o Pampa e depois para a Amazônia usando a tupla `ordemFases = (FaseCaatinga, FasePampa, FaseAmazonia)` sem acoplamento rígido.
3. **Separação por Bioma:**
   - **Caatinga (`codigo/caatinga/`):** controla hidratação, dano por calor (`Sobrevivencia`), cactos e inimigos (`Calango`).
   - **Pampa (`codigo/pampa/`):** controla ciclo de chuva (`Chuva`), elevação da água (`Agua`), oxigênio (`Status`), plataformas que afundam (`Plataforma` em `plataformas_pampa.py`), perigos aquáticos (`Perigos`) e tempestade/relâmpagos (`Clima`).
   - **Amazônia (`codigo/amazonia/`):** controla focos de incêndio, animais/perigos e a batalha contra o chefe `TupaAcu` com chuva de bolas de fogo (`ChuvaBolasFogo`).
4. **Camada de Interface e HUD (`codigo/telas/`):**
   - `interface.py` implementa uma fonte pixel art própria (matrizes 5x7 em `_GLIFOS` e acentos em `_ACENTOS`), além da classe `TelaFinal` usada na conclusão das fases da Caatinga e do Pampa.
   - `hud.py` implementa o `Painel` (inventário de coletáveis, barras de vida/energia/oxigênio/fogos, tela de morte e tela de vitória final).
   - `tela_inicial.py` implementa o menu principal e a janela interativa de tutorial (reutilizada também pelo atalho de menu dentro das fases).

## Ferramentas, Bibliotecas e Frameworks Utilizados

| Recurso | Categoria | Justificativa de Uso |
|---|---|---|
| **Python 3** | Linguagem de programação | Linguagem adotada na disciplina de Introdução à Programação; oferece sintaxe clara, tipagem dinâmica, rápida prototipação e ótima legibilidade para trabalho em equipe. |
| **Pygame (`pygame-ce`)** | Biblioteca multimídia / 2D | Principal biblioteca utilizada para desenvolvimento de jogos 2D em Python. Fornece gerenciamento de janela e eventos (`pygame.display`, `pygame.event`), superfícies e desenho (`pygame.Surface`, `pygame.draw`), detecção de colisões (`pygame.Rect`, `pygame.sprite`), controle de FPS (`pygame.time.Clock`) e áudio (`pygame.mixer`). |
| **`math`** | Biblioteca padrão Python | Usada em cálculos trigonométricos (`math.sin`, `math.cos`, `math.tau`) para animações suaves, ondas da água (`agua_pampa.py`), flutuação de botões (`tela_inicial.py`), partículas e síntese de ondas sonoras (`audio.py`). |
| **`random`** | Biblioteca padrão Python | Usada para geração pseudoaleatória de gotas de chuva e relâmpagos (`efeitos_pampa.py`), partículas e confetes (`introducao.py`, `interface.py`, `hud.py`), tremor de troncos (`plataformas_pampa.py`) e posicionamento procedural na Amazônia (`fase.py`). |
| **`os` e `sys`** | Biblioteca padrão Python | Usados para construção de caminhos absolutos/portáveis até a pasta `recursos/` (`os.path.join`, `os.path.dirname`) e encerramento seguro da aplicação (`sys.exit`). |
| **`array`, `functools` e `operator`** | Biblioteca padrão Python | Utilizados em `audio.py` para síntese procedural de áudio em buffers PCM (`array`), cache de resultados (`lru_cache`) e soma de canais/amostras (`add`). |
| **Git e GitHub** | Controle de versão | Utilizados pela equipe para versionamento do código, integração das fases desenvolvidas paralelamente e histórico de alterações. |
| **VS Code** | Editor / IDE | Ambiente utilizado para edição, organização de pastas, depuração e execução do projeto. |

## Conceitos de Introdução à Programação Utilizados no Projeto

Diversos conceitos fundamentais ensinados na disciplina de Introdução à Programação foram aplicados diretamente na construção do jogo:

1. **Variáveis e Constantes:**
   - Definição de parâmetros globais de física, resolução e controles em `elnigma/codigo/configuracoes.py` (`larguraTela`, `alturaTela`, `gravidade`, `velocidadeCorrida`, `velocidadePulo`), além de constantes de balanceamento como `TEMPO_TRONCO` e `TEMPO_ENCHARCADO` em `elnigma/codigo/pampa/plataformas_pampa.py`.
2. **Tipos de Dados e Estruturas Compostas (Listas, Tuplas e Dicionários):**
   - **Dicionários (`dict`):** mapeamento de teclas em `controles` (`configuracoes.py`), armazenamento de itens em `Inventario.itens` (`inventario.py`), tabela de glifos `_GLIFOS` e `_ACENTOS` (`telas/interface.py`), e cache de superfícies/imagens (`_cache_texto` em `interface.py`, `_luzes` em `efeitos_pampa.py`).
   - **Listas (`list`):** gerenciamento dinâmico de plataformas (`criar_fase()` em `plataformas_pampa.py`), gotas de chuva, respingos, partículas e confetes (`efeitos_pampa.py`, `introducao.py`, `hud.py`).
   - **Tuplas (`tuple`):** configurações imutáveis como cores RGB, `ordemFases` em `jogo.py`, `SLIDES` em `introducao.py` e `FASES` em `agua_pampa.py`.
3. **Estruturas Condicionais (`if`, `elif`, `else`):**
   - Controle de estados do jogo (`"menu"`, `"jogando"`, morte e vitória) em `Jogo._tratarEventos` e `Jogo._atualizar` (`jogo.py`).
   - Lógica de colisão horizontal e vertical, física dentro e fora da água em `FasePampa.atualizar` (`fase.py`), e máquina de estados das plataformas (`"parada"`, `"afundando"`, `"sumida"`) em `Plataforma.atualizar` (`plataformas_pampa.py`).
4. **Laços de Repetição (`for` e `while`):**
   - **Laço `while`:** loop principal do jogo em `Jogo.executar()` (`jogo.py`) e loop de slides da narrativa em `executar_introducao()` (`introducao.py`).
   - **Laço `for`:** iteração sobre eventos do Pygame, atualização e desenho de plataformas, inimigos, coletáveis, partículas e renderização pixel a pixel da fonte em `_pixels()` (`telas/interface.py`).
5. **Funções e Modularização:**
   - Separação de responsabilidades em funções reutilizáveis, como `criar_fase()` (`plataformas_pampa.py`), `_quebrar_linhas()` (`introducao.py`), `texto()` e `renderizar_texto()` (`telas/interface.py`), e `teclaPressionada()` (`configuracoes.py`).
6. **Manipulação de Strings e Formatação (`f-strings`):**
   - Quebra automática de linhas e efeito máquina de escrever em `introducao.py`.
   - Formatação do cronômetro `MM:SS` nas telas de vitória (`f"TEMPO {segundos // 60:02d}:{segundos % 60:02d}"` em `telas/interface.py` e `telas/hud.py`) e contagem de fogos em `hud.py`.
7. **Tratamento de Exceções (`try / except`):**
   - Carregamento seguro de imagens e áudio em `introducao.py` (`_carregar_fundo`, `_tocar_musica`, `_carregar_som`), `tela_inicial.py` (`_carregarFundo`) e `fase.py`, evitando que a falta de um arquivo interrompa o jogo.
8. **Programação Orientada a Objetos (Classes, Objetos, Encapsulamento, Herança e Polimorfismo):**
   - **Classes e Objetos:** `Jogo`, `Jogador`, `Inventario`, `Plataforma`, `Clima`, `Chuva`, `Agua`, `TelaInicial`, `Painel`, `TelaFinal`, `MenuDev`, `FaseCaatinga`, `FasePampa` e `FaseAmazonia`.
   - **Herança:** `Jogador` (`jogador.py`) e os itens coletáveis (`coletaveis.py`) herdam de `pygame.sprite.Sprite`.
   - **Polimorfismo:** as classes `FaseCaatinga`, `FasePampa` e `FaseAmazonia` implementam os mesmos métodos principais (`atualizar`, `desenhar`, `concluida`, `irParaFim`), permitindo que `Jogo` as trate de maneira uniforme.

## Galeria do Projeto

<img width="3072" height="1920" alt="Captura de tela de 2026-12-11 03-11-49" src="https://github.com/user-attachments/assets/b63ae396-d645-485e-95e5-c57238b9d284" />
<img width="3072" height="1920" alt="Captura de tela de 2026-12-11 03-10-08" src="https://github.com/user-attachments/assets/4fba1005-7a55-45f1-8b3d-fc1a7ccee37b" />
<img width="3072" height="1920" alt="Captura de tela de 2026-12-11 03-10-29" src="https://github.com/user-attachments/assets/aba0ce22-997d-4c40-82ac-1a0695c46f5f" />
<img width="3072" height="1920" alt="Captura de tela de 2026-12-11 03-10-41" src="https://github.com/user-attachments/assets/8c5f363d-89db-47e5-9f9c-b8c8ab53bf4b" />
<img width="3072" height="1920" alt="Captura de tela de 2026-12-11 03-10-53" src="https://github.com/user-attachments/assets/cdf0297f-cb0f-4114-8f14-59c35c0bd14a" />



