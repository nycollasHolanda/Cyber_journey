# CYBER_JOURNEY

Jogo de batalha por turnos desenvolvido em Python com Pygame, no qual você assume o papel de um hacker tentando invadir os servidores de uma empresa.

Cada ferramenta possui características próprias: algumas causam dano ao servidor, outras ajudam a preservar seu anonimato. Entretanto, toda ação gera algum nível de **ruído**, que consome o **sigilo** (a vida do hacker).

Seu objetivo é invadir os servidores antes que seja descoberto.

## Demonstração

[https://github.com/nycollasHolanda/Cyber_journey/raw/refs/heads/main/assets/demos/Cyber_journey.mp4](https://github.com/user-attachments/assets/91ec3344-a535-4a2c-ace1-08cf0688d4fc)

## Como jogar

O objetivo é zerar a vida do servidor sem zerar a sua.

1. Escolha um time (Red, Blue ou Purple).
2. A cada turno, escolha uma ferramenta:
   - **Ataque e força bruta:** causam dano ao servidor e geram ruído, que consome a vida do hacker.
   - **Defesa:** recupera a vida do hacker, gerando pouco ruído.
3. Depois da sua ação, o servidor reage no próprio turno. Cada servidor possui um comportamento diferente: o Servidor Web fortalece sua defesa, enquanto os demais rastreiam seu IP e causam dano ao hacker.
4. Se os dois lados zerarem a vida no mesmo turno, você perde.
5. Vença os três servidores em sequência. A vida do hacker é restaurada a cada fase.

### Fraquezas

Cada servidor possui vulnerabilidades específicas. Quando uma ferramenta explora uma dessas vulnerabilidades, o dano recebe um bônus de **1,5x**, aplicado antes do desconto da defesa do servidor.

A prévia de dano exibida no menu de ferramentas já considera esse bônus. Por isso, vale comparar os valores antes de escolher sua ferramenta.

### Valores aproximados

Dano, cura e ruído sofrem uma variação aleatória entre 80% e 120% a cada utilização.

Por esse motivo, as prévias apresentam valores aproximados, identificados com `~`. O valor real é exibido no terminal após a utilização da ferramenta.

### Times

| Time | Multiplicador de dano | Multiplicador de ruído | Estilo |
|---|---:|---:|---|
| Red Team | x1,5 | x1,5 | Ofensivo: muito dano, muito ruído |
| Blue Team | x0,7 | x0,6 | Defensivo: pouco dano, pouco ruído |
| Purple Team | x1,0 | x1,0 | Equilibrado |

O multiplicador de ruído do time também se aplica ao rastreamento realizado pelos servidores.

### Ferramentas

| Ferramenta | Tipo | Fraqueza explorada |
|---|---|---|
| SQLMap | Ataque | `sql_injection` |
| Phishing/SET | Ataque | `senha_fraca` |
| Hydra | Força bruta | `senha_fraca` |
| MetaSploit | Força bruta | `permissao_fraca` |
| ProxyChains | Defesa | - |
| Rede Tor | Defesa | - |
| Log Cleaner | Defesa | - |
| VeraCrypt | Defesa | - |

A lista completa de ferramentas, incluindo os valores de dano, cura e ruído, está disponível em `modelo/catalogo.py` e também na tela **FERRAMENTAS** do menu.

### Servidores

| Fase | Servidor | Comportamento no próprio turno |
|---|---|---|
| 1 | Servidor Web | Ativa um WAF e aumenta a própria defesa até um limite; depois causa pouco dano. |
| 2 | Servidor de Arquivos | Rastreia o IP e consome a vida do hacker. |
| 3 | Banco de Dados | Aumenta a defesa até um limite e realiza rastreamentos mais fortes. |

### Controles

| Ação | Teclas |
|---|---|
| Mover | Setas ou WASD |
| Confirmar | Z, Enter ou Espaço |
| Voltar | X, Esc ou Backspace |
| Tela cheia | F11 |

O mouse também pode ser utilizado nos menus: clique esquerdo para confirmar e clique direito para voltar.

## Como executar

**Requisitos:** Python 3 e [pygame-ce](https://pyga.me/).

Instale a dependência:

```bash
pip install pygame-ce
```

Execute o jogo:

```bash
python main.py
```

Os comandos devem ser executados a partir da pasta raiz do projeto, onde está localizado o arquivo `main.py`.

## Estrutura do projeto

```text
Cyber_journey/
├── main.py              # ponto de entrada
├── assets/imagens/      # imagens do hacker e dos servidores
├── modelo/              # regras do jogo (não depende do pygame)
│   ├── batalha.py       # turnos, vida dos dois lados e fim de jogo
│   ├── catalogo.py      # classe Catalogo e ferramentas padrão
│   ├── ferramentas.py   # Ferramentas, Ataque, Bruta e Defesa
│   ├── personagem.py    # Personagem e os times
│   └── servidores.py    # Servidor e os três servidores do jogo
└── interface/           # componentes que utilizam pygame
    ├── config.py        # tamanhos, cores e caminhos das imagens
    ├── jogo.py          # janela, loop principal e troca de telas
    ├── recursos.py      # cache de fontes e imagens
    ├── desenho.py       # funções de desenho e texto animado
    └── telas/           # menu, seleção de time, catálogo, batalha e fim
```

A pasta `modelo` não importa nenhum módulo de `interface`. Dessa forma, as regras do jogo podem ser testadas ou simuladas independentemente da interface gráfica.

## Diagrama UML

O diagrama abaixo representa a arquitetura orientada a objetos do projeto, incluindo as principais classes, heranças, relacionamentos, mixins e estruturas responsáveis pelo funcionamento das batalhas.

```mermaid
classDiagram
    direction TB

    class Time {
        <<abstract>>
        -mult_dano
        -mult_ruido
        +nome*
        +descricao*
        +modificar_dano(dano)
        +modificar_ruido(ruido)
    }
    class RedTeam {
        +nome
        +descricao
    }
    class BlueTeam {
        +nome
        +descricao
    }
    class PurpleTeam {
        +nome
        +descricao
    }
    Time <|-- RedTeam
    Time <|-- BlueTeam
    Time <|-- PurpleTeam

    class Personagem {
        -nome
        -time
        -vida
        -ataque
        +calcular_dano(dano_base)
        +calcular_ruido(ruido_base)
    }
    Personagem --> Time : time

    class Ferramentas {
        <<abstract>>
        -nome
        -descricao
        -danoSigilo
        -comando
        +usar()*
    }
    class FerramentasAtaque {
        -dano
        -fraqueza
        +usar()
    }
    class FerramentasBruta {
        +usar()
    }
    class FerramentasDefesa {
        -defesa
        +usar()
    }
    Ferramentas <|-- FerramentasAtaque
    FerramentasAtaque <|-- FerramentasBruta
    Ferramentas <|-- FerramentasDefesa

    class Catalogo {
        -ferramentas
        +adicionar(ferramenta)
        +por_tipo(tipo)
        +padrao()$
        +__len__()
        +__getitem__(indice)
        +__iter__()
    }
    Catalogo "1" o-- "*" Ferramentas

    class DefesaMixin {
        -defesa
        #_iniciar_defesa(defesa)
        +fortalecer(valor)
        +aplicar_defesa(dano)
    }
    class VulnerabilidadeMixin {
        +BONUS_VULNERABILIDADE$
        -vulnerabilidades
        #_iniciar_vulnerabilidades(vulnerabilidades)
        +tem_vulnerabilidade(vulnerabilidade)
        +corrigir_vulnerabilidade(vulnerabilidade)
        +aplicar_bonus_vulnerabilidade(dano, vulnerabilidade)
    }
    class Servidor {
        <<abstract>>
        -nome
        -vida_maxima
        -vida
        -alvo
        +derrotado
        +descricao*
        +reagir()*
        +estimar_dano(dano, fraqueza)
        +receber_dano(dano, fraqueza)
    }
    class ServidorWeb {
        +descricao
        +reagir()
    }
    class ServidorArquivos {
        +descricao
        +reagir()
    }
    class ServidorBanco {
        +descricao
        +reagir()
    }
    DefesaMixin <|-- Servidor
    VulnerabilidadeMixin <|-- Servidor
    Servidor <|-- ServidorWeb
    Servidor <|-- ServidorArquivos
    Servidor <|-- ServidorBanco

    class ResultadoTurno {
        <<dataclass>>
        +ferramenta
        +dano
        +ruido
        +cura
        +explorou_fraqueza
    }
    class ResultadoServidor {
        <<dataclass>>
        +mensagem
        +dano_hacker
    }

    class Batalha {
        +ESCOLHENDO_FERRAMENTA$
        +TURNO_SERVIDOR$
        +FIM$
        -personagem
        -servidor
        -vida_hacker_max
        -vida_hacker
        -etapa
        +hackeado
        +descoberto
        +venceu
        +terminou
        +usar_ferramenta(ferramenta)
        +turno_servidor()
        +aplicar_efeito(dano_servidor, ruido, cura, fraqueza)
        +resultado()
        -aplicar_ferramenta(ferramenta)
        -exigir_etapa(etapa, mensagem)
    }
    Batalha --> Personagem
    Batalha --> Servidor
    Batalha ..> Ferramentas : usa
    Batalha ..> ResultadoTurno : devolve
    Batalha ..> ResultadoServidor : devolve
    Servidor ..> ResultadoServidor : cria
```

## Conceitos de POO utilizados

O desenvolvimento do projeto utiliza diferentes conceitos da Programação Orientada a Objetos (POO):

- **Classes abstratas:** `Ferramentas`, `Servidor`, `Time` e `Tela` definem contratos que suas subclasses devem seguir.
- **Herança:** `FerramentasBruta` herda de `FerramentasAtaque`; os servidores e os times também herdam de suas respectivas classes-base.
- **Polimorfismo:** a classe `Batalha` chama `servidor.reagir()` sem precisar conhecer a implementação específica de cada servidor.
- **Mixins:** `DefesaMixin` e `VulnerabilidadeMixin` fornecem funcionalidades reutilizáveis relacionadas à defesa e às vulnerabilidades dos servidores.
- **Encapsulamento:** utilização de atributos privados e propriedades para controlar o acesso aos dados.
- **Dataclasses:** `ResultadoTurno` e `ResultadoServidor` transportam os dados resultantes das ações e reações durante uma batalha.

## Como modificar o jogo

O projeto foi estruturado para facilitar a adição de novas ferramentas, servidores e ajustes nas mecânicas existentes.

### Adicionar uma ferramenta

Em `modelo/catalogo.py`, você pode acrescentar uma ferramenta à lista de `Catalogo.padrao()` ou utilizar o método `catalogo.adicionar(...)`.

Exemplos:

```python
# (nome, descricao, dano, ruido, comando=..., fraqueza=...)
FerramentasAtaque(
    "Nikto",
    "Escaneia falhas conhecidas em servidores web.",
    18,
    7,
    comando="nikto -h {alvo}",
    fraqueza="xss"
)

# (nome, descricao, cura, ruido, comando=...)
FerramentasDefesa(
    "MAC Changer",
    "Troca o endereço MAC da placa de rede.",
    22,
    4,
    comando="macchanger -r eth0"
)
```

O marcador `{alvo}` no comando é substituído pelo endereço do servidor (por exemplo, `web.corp`) no terminal da batalha.

O nome da fraqueza informado na ferramenta precisa corresponder a uma vulnerabilidade existente no servidor.

### Adicionar um servidor

1. Em `modelo/servidores.py`, crie uma subclasse de `Servidor`, implementando `descricao` e `reagir()`:

```python
class ServidorEmail(Servidor):
    def __init__(self):
        super().__init__(
            nome="Servidor de Email",
            vida=220,
            defesa=7,
            alvo="mail.corp",
            vulnerabilidades=["senha_fraca", "xss"],
        )

    @property
    def descricao(self):
        return "Guarda as caixas de entrada da empresa."

    def reagir(self):
        return ResultadoServidor(
            "Filtro de spam ativado",
            dano_hacker=3
        )
```

2. Adicione a imagem correspondente em `assets/imagens/` e registre sua chave em `IMAGENS`, no arquivo `interface/config.py`.
3. Inclua o novo servidor na lista `FASES`, em `interface/jogo.py`.

### Ajustar o balanceamento

Os principais valores de balanceamento estão distribuídos em poucos lugares:

- **Personagem:** vida e ataque.
- **Times:** multiplicadores de dano e ruído.
- **Servidores:** vida, defesa e vulnerabilidades.
- **Catálogo:** valores de dano, cura e ruído das ferramentas.
- **Batalha:** variação aleatória entre 80% e 120%, aplicada em `Batalha.aplicar_efeito()`.

## Licença

Este projeto está disponibilizado sob a licença **MIT**.

Isso permite utilizar, copiar, modificar, distribuir e comercializar o software, inclusive em projetos derivados e fechados, desde que os avisos de direitos autorais e o texto da licença sejam preservados.

Consulte o arquivo [`LICENSE`](./LICENSE) para acessar os termos completos da licença.
