# Cyber_Journey

Jogo em Python (Pygame) de invasão por turnos, feito como trabalho final de **Programação Orientada a Objetos**. Você é um hacker que precisa invadir três servidores sem ser descoberto, usando ferramentas reais de segurança e respondendo perguntas sobre vulnerabilidades.

O foco do projeto é o **modelo orientado a objetos**. Por isso o código está dividido em duas partes: `modelo/`, com as regras do jogo (sem Pygame), e `interface/`, com a parte gráfica.

## Integrantes

- Antonio Nycollas de Holanda Freitas
- Pedro Victor Bezerra de Sousa
- Paulo Cavalcante Vieira Junior

## Como jogar

### Objetivo

Cada fase tem uma **barra de invasão** de 0 a 100 que começa em 50.

- Chegou a **100**: o servidor foi hackeado e você avança de fase.
- Caiu a **0**: você foi descoberto e a fase termina.

### Como funciona um turno

1. **Escolha uma ferramenta** do catálogo.
   - Ferramentas de **ataque** e de **força bruta** fazem a barra avançar, mas geram ruído.
   - Ferramentas de **defesa** (anonimato, limpeza de rastros) também avançam a barra e geram pouco ruído.
2. **O servidor reage** com uma pergunta de múltipla escolha sobre segurança.
   - **Acertou**: a barra avança.
   - **Errou**: você faz ruído e a barra diminui.

### Os três times

O time escolhido altera o dano e o ruído de todas as suas ações.

| Time | Dano | Ruído | Estilo |
|---|---|---|---|
| Red Team | x1.5 | x1.5 | Ofensivo: causa mais dano, mas faz muito ruído |
| Blue Team | x0.7 | x0.6 | Defensivo: causa menos dano, mas faz pouco ruído |
| Purple Team | x1.0 | x1.0 | Equilibrado |

### Os três servidores (fases)

| Fase | Servidor | Defesa | Perguntas | Vulnerabilidades |
|---|---|---|---|---|
| 1 | Servidor Web | 5 | 1 | SQL Injection, XSS |
| 2 | Servidor de Arquivos | 8 | 2 | Permissão fraca, senha fraca |
| 3 | Banco de Dados | 12 | 3 | Senha fraca |

### Ferramentas

| Tipo | Ferramenta | Dano / Defesa | Ruído |
|---|---|---|---|
| Ataque | SQLMap | 15 | 15 |
| Ataque | Phishing/SET | 20 | 12 |
| Força bruta | Hydra | 28 | 22 |
| Força bruta | MetaSploit | 30 | 25 |
| Defesa | ProxyChains | 12 | 5 |
| Defesa | Rede Tor | 18 | 8 |
| Defesa | Log Cleaner | 15 | 6 |
| Defesa | VeraCrypt | 20 | 15 |

### Fórmulas

```
dano final  = (dano da ferramenta + ataque do personagem) x multiplicador de dano do time
ruído final = ruído da ferramenta x multiplicador de ruído do time
```

## Como executar

Requisitos: **Python 3.10 ou superior** e a biblioteca **Pygame**.

```bash
pip install pygame
python main.py
```

Rode sempre a partir da **raiz do projeto** (a pasta onde está o `main.py`), para que os imports e os caminhos das imagens funcionem.

Dica: a tecla **F11** alterna tela cheia, e a janela pode ser redimensionada.

## Estrutura do projeto

```
Cyber_journey/
├── main.py                  # Ponto de entrada do jogo
├── README.md
│
├── modelo/                  # Regras do jogo (POO puro, sem Pygame)
│   ├── personagem.py        # Time (RedTeam, BlueTeam, PurpleTeam) e Personagem
│   ├── ferramentas.py       # Ferramentas e subclasses (Ataque, Bruta, Defesa)
│   ├── catalogo.py          # Lista de ferramentas disponíveis
│   ├── servidores.py        # Mixins, Servidor e os 3 servidores
│   ├── reacao.py            # Reacao (pergunta do servidor) e as perguntas de cada fase
│   └── batalha.py           # Controla a barra de invasão e as etapas do turno
│
├── interface/               # Parte gráfica (Pygame)
│   ├── jogo.py              # Janela, loop principal e troca de telas
│   ├── config.py            # Tamanhos, cores e caminhos das imagens
│   ├── recursos.py          # Carregamento e cache de fontes e imagens
│   ├── desenho.py           # Funções de desenho (barra, caixas, texto digitado)
│   └── telas/               # Todas as telas do jogo (herdam de Tela)
│
├── assets/imagens/          # Imagens do hacker e dos servidores
└── docs/
    ├── Diagrama.png         # Diagrama de classes (UML)
    └── Diarios_De_IA/       # Diários de uso de IA de cada integrante
```

A regra de dependência é: `interface` pode importar `modelo`, mas `modelo` **nunca** importa `interface`. Assim, todas as regras do jogo podem ser lidas e testadas sem abrir uma janela.

## Conceitos de POO aplicados

| Conceito | Onde aparece |
|---|---|
| **Classes abstratas** | `Time`, `Servidor` e `Ferramentas` (via `ABC` e `@abstractmethod`) |
| **Herança** | `RedTeam`, `BlueTeam` e `PurpleTeam` herdam de `Time`; os três servidores herdam de `Servidor`; as ferramentas herdam de `Ferramentas`; as telas herdam de `Tela` |
| **Polimorfismo** | Cada ferramenta implementa seu próprio `usar()`; cada time e cada servidor define seu `nome` e sua `descricao` |
| **Herança múltipla / Mixins** | `Servidor` combina `DefesaMixin` e `VulnerabilidadeMixin` |
| **Encapsulamento** | Atributos privados (`__atributo`) com acesso por `@property` em todo o modelo |
| **Composição** | `Batalha` possui um `Personagem`, um `Servidor` e uma lista de `Reacao`; `Personagem` possui um `Time` |
| **Agregação** | `Jogo` mantém o catálogo de ferramentas |
| **Validação no construtor** | `Reacao` e `Batalha` levantam `ValueError` para dados inválidos |
| **Máquina de estados** | `Batalha` controla as etapas (`escolhendo_ferramenta`, `respondendo_quiz`, `fim`) e impede ações fora de hora com `RuntimeError` |

## Diagrama de classes

O diagrama UML completo está em [`docs/Diagrama.png`](docs/Diagrama.png).

## Tecnologias

- Python
- Pygame