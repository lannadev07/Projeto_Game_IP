# Projeto_Game_IP
## Repositório destinado a organização e documentação do nosso projeto em Introdução a Programação - UFPE.



<img width="2172" height="724" alt="image" src="https://github.com/user-attachments/assets/1bebe587-5a46-4f7e-a374-02f4f78b2bd9" />

# ElÑigma

**Disciplina:** Introdução à Programação (IP) — UFPE  
**Título do Projeto:** ElÑigma  
**Membros da Equipe:**
- Ana Ribeiro
- Isabela Vitória
- Lanna Marculino
- Mayadni Neves
- Paula Ramos
- Pierre Davi

---

## 1. Visão Geral do Projeto

**ElÑigma** é um jogo de plataforma 2D em Python desenvolvido para a disciplina de Introdução à Programação da UFPE. O jogador acompanha um policial florestal em uma jornada por três biomas brasileiros afetados pelos efeitos extremos do fenômeno El Niño:

1. **Caatinga:** seca severa, calor que drena vida, cactos, calangos e necessidade de atingir 100% de hidratação para liberar a porta de saída.
2. **Pampa:** chuvas intensas, tempestades com relâmpagos, enchente dinâmica (nível da água sobe e desce), controle de oxigênio ao mergulhar e troncos/solos que afundam.
3. **Amazônia:** incêndios florestais que precisam ser apagados com o cantil de água e batalha final contra o chefe **Tupã-Açu**.

---

## 2. Arquitetura do Projeto e Organização do Código

O projeto foi organizado de forma modular dentro da pasta `elnigma/`, separando o ponto de entrada, o gerenciador principal do loop do jogo, as configurações globais, as mecânicas compartilhadas do personagem, a camada de interface/HUD e os pacotes específicos de cada bioma.

### Estrutura de Diretórios

```text
Projeto_Game_IP/
├── README.md
├── imagens/                          # Capturas de tela do jogo em execução
└── elnigma/
    ├── principal.py                  # Ponto de entrada da aplicação (chama Jogo().executar())
    ├── ferramentas/                  # Scripts auxiliares para geração de sprites e fundos
    │   ├── gerarFundo.py
    │   └── gerarSprites.py
    ├── recursos/                     # Assets visuais e sonoros (fundos, personagem, sons)
    └── codigo/
        ├── __init__.py
        ├── configuracoes.py          # Resolução lógica (960x540), física base e controles
        ├── jogo.py                   # Classe Jogo: loop principal, estados, eventos e transições
        ├── jogador.py                # Classe Jogador: física, colisão, energia, dano e animação
        ├── animacao.py               # Controle de quadros e avanço por passada de sprite
        ├── audio.py                  # Síntese procedural de efeitos sonoros e música
        ├── inventario.py             # Classe Inventario: armazenamento e consumo de itens
        ├── coletaveis.py             # Água, açaí, kits médicos, partículas e textos flutuantes
        ├── introducao.py             # Narrativa inicial com efeito máquina de escrever
        ├── menu_dev.py               # Mini menu superior (acesso de desenvolvedor por senha)
        ├── fase.py                   # Classes das fases: FaseCaatinga, FasePampa e FaseAmazonia
        ├── telas/
        │   ├── interface.py          # Fonte pixel 5x7, barras de status, clima, meta e TelaFinal
        │   ├── hud.py                # Classe Painel: HUD em jogo, tela de derrota e vitória final
        │   └── tela_inicial.py       # Classe TelaInicial: menu principal e janela de tutorial
        ├── caatinga/                 # Efeitos, terreno/calangos e sobrevivência (hidratação/calor)
        │   ├── efeitos_caatinga.py
        │   ├── sobrevivencia_caatinga.py
        │   └── terreno_caatinga.py
        ├── pampa/                    # Água/chuva, tempestade, perigos e plataformas móveis
        │   ├── agua_pampa.py
        │   ├── efeitos_pampa.py
        │   ├── perigos_pampa.py
        │   ├── plataformas_pampa.py
        │   └── terreno_pampa.py
        └── amazonia/                 # Cenário animado, perigos e chefe final Tupã-Açu
            ├── boss_tupa.py
            └── efeitos_amazonia.py
```

### Como o Código Funciona em Conjunto

1. **Inicialização e Loop Principal (`principal.py` e `codigo/jogo.py`):**
   - `principal.py` instancia `Jogo()` e executa `executar()`.
   - A classe `Jogo` mantém o estado global (`"menu"` ou `"jogando"`), ajusta a área visível para manter a proporção `960x540` em tela cheia ou janela (`_atualizarAreaVisivel`), processa entradas (`_tratarEventos`), atualiza a lógica (`_atualizar`) e desenha a cena (`_desenhar`).
2. **Contrato Polimórfico das Fases (`codigo/fase.py`):**
   - `FaseCaatinga`, `FasePampa` e `FaseAmazonia` expõem os mesmos métodos de controle (`atualizar(jogador)`, `desenhar(superficie, escala, deslocamento)`, `concluida(jogador)` e `irParaFim(jogador)`).
   - A tupla `ordemFases = (FaseCaatinga, FasePampa, FaseAmazonia)` em `jogo.py` permite avançar entre os biomas de maneira uniforme.
3. **Separação por Bioma (`caatinga/`, `pampa/`, `amazonia/`):**
   - Cada fase possui seus próprios módulos de ambiente, inimigos e regras específicas sem poluir os demais biomas.
4. **Interface Unificada (`telas/`):**
   - `interface.py` define a fonte pixel art 5x7 (`_GLIFOS`, `_ACENTOS`), barras de progresso, indicador de clima e a `TelaFinal` (usada nas vitórias de Caatinga e Pampa).
   - `hud.py` gerencia o `Painel` (inventário de coletáveis, barras de vida/energia/oxigênio/fogos, tela de morte e tela de vitória final contra o Tupã-Açu).
   - `tela_inicial.py` implementa o menu principal e a janela interativa de tutorial (abas de Comandos e Fases/Objetivos).

---

## 3. Galeria do Projeto (Capturas de Tela)

Abaixo estão capturas de tela reais obtidas a partir da execução do sistema:

### Tela Inicial e Tutorial
| Tela Inicial | Tutorial (Comandos e Fases) |
|---|---|
| ![Tela Inicial](./imagens/tela_inicial.png) | ![Tutorial](./imagens/tutorial.png) |

### As Três Fases e o Chefe Final
| Fase 1 — Caatinga | Fase 2 — Pampa |
|---|---|
| ![Fase Caatinga](./imagens/fase_caatinga.png) | ![Fase Pampa](./imagens/fase_pampa.png) |

| Fase 3 — Amazônia | Chefe Final — Tupã-Açu |
|---|---|
| ![Fase Amazônia](./imagens/fase_amazonia.png) | ![Boss Tupã-Açu](./imagens/boss_tupa.png) |

---

## 4. Ferramentas, Bibliotecas e Frameworks Utilizados

| Ferramenta / Biblioteca | Categoria | Justificativa de Uso |
|---|---|---|
| **Python 3** | Linguagem de programação | Linguagem oficial da disciplina de Introdução à Programação; possui sintaxe limpa, tipagem dinâmica e curva de aprendizado acessível para o desenvolvimento rápido de protótipos em equipe. |
| **Pygame (`pygame-ce`)** | Biblioteca de jogos 2D | Biblioteca padrão para criação de jogos 2D em Python. Fornece controle de janela e resolução (`pygame.display`), fila de eventos de teclado/mouse (`pygame.event`), superfícies e desenho vetorial/pixel (`pygame.Surface`, `pygame.draw`), detecção de colisões (`pygame.Rect`, `pygame.sprite`), controle de taxa de quadros (`pygame.time.Clock`) e áudio (`pygame.mixer`). |
| **`math`** | Biblioteca padrão Python | Utilizada em cálculos trigonométricos (`math.sin`, `math.cos`, `math.tau`) para ondas da enchente (`agua_pampa.py`), levitação do chefe (`boss_tupa.py`), flutuação de botões (`tela_inicial.py`), partículas e síntese sonora (`audio.py`). |
| **`random`** | Biblioteca padrão Python | Utilizada na geração aleatória de gotas de chuva, raios e entulho (`efeitos_pampa.py`, `perigos_pampa.py`), confetes (`hud.py`, `interface.py`), tremor de troncos (`plataformas_pampa.py`) e posicionamento procedural de plataformas na Amazônia (`fase.py`). |
| **`os` e `sys`** | Biblioteca padrão Python | Utilizadas para montar caminhos de arquivos independentes do sistema operacional (`os.path.join`, `os.path.dirname`) para imagens/sons em `recursos/` e para encerramento seguro do programa (`sys.exit`). |
| **`array`, `functools` e `operator`** | Biblioteca padrão Python | Utilizadas em `audio.py` para geração procedural de efeitos sonoros e música em buffers PCM sem depender de arquivos externos pesados. |
| **Git e GitHub** | Controle de versão | Utilizados para gerenciar branches individuais, Pull Requests, revisão e integração do trabalho paralelo dos 6 integrantes. |
| **VS Code** | Editor / IDE | Ambiente utilizado para edição de código, organização de diretórios e execução local do projeto. |

---

## 5. Divisão de Trabalho no Grupo

Com base na organização dos módulos e no histórico de desenvolvimento do repositório, as responsabilidades foram distribuídas entre os integrantes da seguinte forma:

- **Lanna Marculino:** Desenvolvimento da fase da **Amazônia** (cenário, entidades, mecânica do chefe final **Tupã-Açu** e barra de vida), implementação do `MenuDev`, tela inicial, sistema de tutorial, cronômetro das fases, ajustes de interface/HUD e documentação (`README.md`).
- **Isabela Vitória:** Desenvolvimento da fase da **Caatinga** (sistema de sobrevivência/hidratação, terreno e inimigos calangos, lógica de vitória e reinício), refatoração arquitetural organizando os módulos em subpacotes por bioma (`caatinga/`, `pampa/`, `amazonia/`, `telas/`), remoção de duplicidades e integração geral.
- **Mayadni Neves:** Desenvolvimento e integração da fase do **Pampa** (movimentação integrada ao personagem principal, perigos aquáticos, troncos rolantes, efeitos climáticos de chuva/tempestade/relâmpagos, áudio e telas).
- **Paula Ramos (Maria Paula):** Desenvolvimento da mecânica central de água e chuva da fase do **Pampa** (`agua_pampa.py` — ciclo de chuva, subida da água e oxigênio) e do sistema de plataformas móveis/troncos que afundam/solo encharcado (`plataformas_pampa.py`).
- **Ana Ribeiro:** Desenvolvimento do sistema de **coletáveis** (`coletaveis.py`), **inventário** (`inventario.py`), animações, partículas e sons de coleta, além da sequência narrativa da **introdução** (`introducao.py`) e ajustes visuais.
- **Pierre Davi:** Estruturação inicial da base da fase da **Amazônia**, encapsulamento da fase do **Pampa** como classe (`FasePampa`) para integração ao núcleo do jogo, além de ajustes de controles e atalhos.

---

## 6. Conceitos de Introdução à Programação Utilizados no Projeto

1. **Variáveis e Constantes:**
   - Constantes globais de resolução, física e controles em `elnigma/codigo/configuracoes.py` (`larguraTela`, `alturaTela`, `gravidade`, `velocidadeCorrida`, `velocidadePulo`) e constantes de tempo em `elnigma/codigo/pampa/plataformas_pampa.py` (`TEMPO_TRONCO`, `TEMPO_ENCHARCADO`).
2. **Estruturas de Dados (Listas, Tuplas e Dicionários):**
   - **Dicionários (`dict`):** mapeamento de teclas em `controles` (`configuracoes.py`), contagem de itens em `Inventario.itens` (`inventario.py`), glifos da fonte pixel `_GLIFOS` e `_ACENTOS` (`telas/interface.py`), e caches de renderização (`_cache_texto`, `_luzes`).
   - **Listas (`list`):** armazenamento de plataformas (`criar_fase()` em `plataformas_pampa.py`), gotas de chuva, respingos, partículas, confetes e fogos nas árvores.
   - **Tuplas (`tuple`):** sequências imutáveis como `ordemFases` (`jogo.py`), `SLIDES` (`introducao.py`), `FASES` (`agua_pampa.py`) e paletas de cores RGB.
3. **Estruturas Condicionais (`if`, `elif`, `else`):**
   - Máquina de estados do jogo em `Jogo._tratarEventos` e `Jogo._atualizar` (`jogo.py`).
   - Verificação de colisões horizontais/verticais, transições de estado das plataformas (`"parada"`, `"afundando"`, `"sumida"`) em `Plataforma.atualizar` (`plataformas_pampa.py`), e física dentro/fora da água em `FasePampa.atualizar` (`fase.py`).
4. **Estruturas de Repetição (`for` e `while`):**
   - **Laço `while`:** loop principal do jogo em `Jogo.executar()` (`jogo.py`) e loop de exibição de slides em `executar_introducao()` (`introducao.py`).
   - **Laço `for`:** iteração sobre fila de eventos, atualização/desenho de plataformas, inimigos, coletáveis, partículas e desenho pixel a pixel da fonte em `_pixels()` (`telas/interface.py`).
5. **Funções e Modularização:**
   - Decomposição do código em funções específicas como `criar_fase()` (`plataformas_pampa.py`), `_quebrar_linhas()` (`introducao.py`), `texto()` e `renderizar_texto()` (`telas/interface.py`), e `teclaPressionada()` (`configuracoes.py`).
6. **Manipulação de Strings e Formatação (`f-strings`):**
   - Quebra automática de texto e efeito máquina de escrever em `introducao.py`.
   - Formatação do tempo de conclusão `MM:SS` nas telas de vitória (`f"TEMPO {segundos // 60:02d}:{segundos % 60:02d}"` em `telas/interface.py` e `telas/hud.py`) e contador de fogos (`f"FOGOS {fogosApagados}/{meta}"` em `hud.py`).
7. **Tratamento de Exceções (`try / except`):**
   - Proteção contra falhas no carregamento de imagens e áudios em `introducao.py` (`_carregar_fundo`, `_tocar_musica`, `_carregar_som`), `tela_inicial.py` (`_carregarFundo`) e `fase.py`.
8. **Programação Orientada a Objetos (POO):**
   - **Classes e Objetos:** `Jogo`, `Jogador`, `Inventario`, `Plataforma`, `Clima`, `Chuva`, `Agua`, `TelaInicial`, `Painel`, `TelaFinal`, `MenuDev`, `FaseCaatinga`, `FasePampa` e `FaseAmazonia`.
   - **Herança:** `Jogador` (`jogador.py`) e os itens em `coletaveis.py` herdam de `pygame.sprite.Sprite`.
   - **Polimorfismo:** `FaseCaatinga`, `FasePampa` e `FaseAmazonia` implementam uma interface comum (`atualizar`, `desenhar`, `concluida`, `irParaFim`), permitindo que `Jogo` gerencie qualquer fase de forma transparente.

---

## 7. Desafios, Erros Enfrentados e Lições Aprendidas

### Qual foi o maior erro cometido durante o projeto? Como vocês lidaram com ele?
O maior erro cometido durante o desenvolvimento foi permitir a **duplicação de arquivos e módulos com nomes semelhantes em diretórios diferentes** durante o trabalho paralelo das equipes (por exemplo, cópias antigas de `agua.py`, `perigos.py`, `plataformas.py`, `efeitos.py`, `telas.py` e `main.py` espalhadas entre a raiz de `codigo/` e a subpasta `pampa/`, além de recursos duplicados). Isso gerou conflitos de merge, importações ambíguas e bugs em que alterações feitas em um arquivo não refletiam no jogo porque outro arquivo estava sendo importado.  
**Como lidamos:** realizamos uma etapa dedicada de refatoração e limpeza no repositório, removendo os módulos duplicados, organizando os arquivos em subpacotes claros por bioma (`caatinga/`, `pampa/`, `amazonia/` e `telas/`), renomeando módulos ambíguos (como `agua_pampa.py`, `perigos_pampa.py`, `plataformas_pampa.py`, `efeitos_pampa.py`) e atualizando todas as importações em `fase.py` e `jogo.py`.

### Qual foi o maior desafio enfrentado durante o projeto? Como vocês lidaram com ele?
O maior desafio técnico foi **integrar três fases com mecânicas, físicas e até resoluções internas distintas dentro de uma mesma arquitetura unificada**. A fase da Caatinga e a da Amazônia operavam em `960x540` com foco em hidratação/calor ou combate ao chefe, enquanto a fase do Pampa havia sido concebida em `800x450` com física própria de nado, correnteza, enchente e efeitos de tempestade/escuridão.  
**Como lidamos:** encapsulamos cada fase em uma classe padronizada (`FaseCaatinga`, `FasePampa`, `FaseAmazonia`) com os mesmos métodos públicos (`atualizar`, `desenhar`, `concluida`, `irParaFim`), adaptamos a `FasePampa` para reutilizar o `Jogador` compartilhado aplicando `ESCALA_VISUAL` para converter a renderização `800x450` para `960x540`, e centralizamos o HUD, coletáveis e telas de fim de jogo nos módulos de `telas/`.

### Quais as lições aprendidas durante o projeto?
1. **Definir a arquitetura e as convenções antes de codificar em grupo:** combinar previamente a estrutura de pastas, nomes de arquivos e assinaturas de classes/métodos evita retrabalho e duplicação de código na hora de integrar as partes.
2. **Uso disciplinado do Git (branches, merges frequentes e revisão):** integrar o código com frequência em pequenas entregas reduz conflitos grandes e facilita identificar rapidamente a origem de regressões.
3. **Modularização e separação de responsabilidades:** separar configurações (`configuracoes.py`), interface (`telas/`), personagem (`jogador.py`) e lógica específica de cada fase (`caatinga/`, `pampa/`, `amazonia/`) tornou o código muito mais fácil de manter, depurar e evoluir.
4. **Testar continuamente após cada modificação:** validar sintaxe, testar cenários específicos (como transições de fase, colisões e efeitos visuais) e manter ferramentas de apoio como o `MenuDev` acelerou bastante a identificação e correção de bugs.

---

## 8. Passo a Passo para Instalar, Compilar e Executar o Projeto

### Pré-requisitos

- **Python 3** instalado (testado com Python 3.14).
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

```bash
pip install pygame-ce
```

*(Caso utilize o Pygame padrão em outro ambiente, o pacote equivalente é `pip install pygame`.)*

### Passo 4: Verificar / compilar os arquivos Python (bytecode)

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
