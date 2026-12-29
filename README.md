# CYBER_JOURNEY

Jogo de batalha por turnos, feito em Python com pygame, em que você é um hacker invadindo servidores de uma empresa. Cada ferramenta causa dano ao servidor, mas faz **ruído**, e o ruído consome o seu **sigilo** (a vida do hacker). Hackeie o servidor antes de ser descoberto.

## Como jogar

O objetivo é zerar a vida do servidor sem zerar a sua.

1. Escolha um time (Red, Blue ou Purple).
2. A cada turno, escolha uma ferramenta:
   - **Ataque e força bruta** causam dano ao servidor e geram ruído, que tira vida do hacker.
   - **Defesa** cura o hacker, com pouco ruído.
3. Depois da sua ação, o servidor reage no turno dele. Cada servidor reage de um jeito: o Servidor Web fortalece a própria defesa, os demais rastreiam o seu IP e tiram vida do hacker.
4. Se os dois zerarem no mesmo turno, você perde.
5. Vença os três servidores em sequência. A vida do hacker é restaurada a cada fase.

### Fraquezas

Cada servidor tem vulnerabilidades. Se a ferramenta explora uma delas, o dano recebe um bônus de 1,5x antes de descontar a defesa do servidor. A prévia mostrada no menu de ferramentas já considera isso, então vale comparar os números antes de escolher.

### Valores aproximados

Dano, cura e ruído sofrem uma variação aleatória de 80% a 120% a cada uso. Por isso a prévia mostra valores com `~`. O valor real aparece no terminal depois do uso.

### Times

| Time | Dano | Ruído | Estilo |
|---|---|---|---|
| Red Team | x1,5 | x1,5 | Ofensivo: muito dano, muito ruído |
| Blue Team | x0,7 | x0,6 | Defensivo: pouco dano, pouco ruído |
| Purple Team | x1,0 | x1,0 | Equilibrado |

O multiplicador de ruído do time também vale para o rastreio do servidor.

### Ferramentas

| Ferramenta | Tipo | Fraqueza que explora |
|---|---|---|
| SQLMap | Ataque | `sql_injection` |
| Phishing/SET | Ataque | `senha_fraca` |
| Hydra | Força bruta | `senha_fraca` |
| MetaSploit | Força bruta | `permissao_fraca` |
| ProxyChains | Defesa | - |
| Rede Tor | Defesa | - |
| Log Cleaner | Defesa | - |
| VeraCrypt | Defesa | - |

A lista completa, com os valores de dano, cura e ruído, está em `modelo/catalogo.py` e também na tela **FERRAMENTAS** do menu.

### Servidores

| Fase | Servidor | Comportamento no turno dele |
|---|---|---|
| 1 | Servidor Web | Ativa um WAF e aumenta a defesa até um limite; depois causa pouco dano |
| 2 | Servidor de Arquivos | Rastreia o IP e tira vida do hacker |
| 3 | Banco de Dados | Aumenta a defesa até um limite e rastreia com mais força |

### Controles

| Ação | Teclas |
|---|---|
| Mover | Setas ou WASD |
| Confirmar | Z, Enter ou Espaço |
| Voltar | X, Esc ou Backspace |
| Tela cheia | F11 |

O mouse também funciona nos menus (clique esquerdo confirma, direito volta).

## Como executar

Requisitos: Python 3 e [pygame-ce](https://pyga.me/).

```bash
pip install pygame-ce
python main.py
```

Execute o comando a partir da pasta raiz do projeto, onde fica o `main.py`.

## Estrutura do projeto

```
Cyber_journey/
├── main.py              # ponto de entrada
├── assets/imagens/      # imagens do hacker e dos servidores
├── docs/                # diagrama e documentação
├── modelo/              # regras do jogo (não depende do pygame)
│   ├── batalha.py       # turnos, vida dos dois lados, fim de jogo
│   ├── catalogo.py      # classe Catalogo e as ferramentas padrão
│   ├── ferramentas.py   # Ferramentas, Ataque, Bruta e Defesa
│   ├── personagem.py    # Personagem e os times
│   └── servidores.py    # Servidor e os três servidores do jogo
└── interface/           # tudo que usa pygame
    ├── config.py        # tamanhos, cores e caminhos das imagens
    ├── jogo.py          # janela, loop principal e troca de telas
    ├── recursos.py      # cache de fontes e imagens
    ├── desenho.py       # funções de desenho e texto animado
    └── telas/           # menu, seleção de time, catálogo, batalha e fim
```

A pasta `modelo` não importa nada de `interface`, então as regras podem ser testadas ou simuladas sem abrir janela.

## Conceitos de POO usados

- **Classes abstratas**: `Ferramentas`, `Servidor`, `Time` e `Tela` definem o contrato que as subclasses seguem.
- **Herança**: `FerramentasBruta` herda de `FerramentasAtaque`; cada servidor e cada time herda da sua base.
- **Polimorfismo**: a `Batalha` chama `servidor.reagir()` sem saber qual servidor é, e cada subclasse reage do seu jeito.
- **Mixins**: `DefesaMixin` e `VulnerabilidadeMixin` dão defesa e fraquezas aos servidores.
- **Encapsulamento**: atributos privados com propriedades de leitura.
- **Dataclasses**: `ResultadoTurno` e `ResultadoServidor` carregam os dados de cada turno da `Batalha` para a interface.

## Como modificar o jogo

### Adicionar uma ferramenta

Em `modelo/catalogo.py`, acrescente uma linha na lista de `Catalogo.padrao()`, ou use `catalogo.adicionar(...)`:

```python
# (nome, descricao, dano, ruido, comando=..., fraqueza=...)
FerramentasAtaque("Nikto", "Escaneia falhas conhecidas em servidores web.", 18, 7,
                  comando="nikto -h {alvo}", fraqueza="xss")

# (nome, descricao, cura, ruido, comando=...)
FerramentasDefesa("MAC Changer", "Troca o endereço MAC da placa de rede.", 22, 4,
                  comando="macchanger -r eth0")
```

`{alvo}` no comando é substituído pelo endereço do servidor (por exemplo `web.corp`) no terminal da batalha. O nome da fraqueza precisa ser igual ao usado no servidor.

### Adicionar um servidor

1. Em `modelo/servidores.py`, crie uma subclasse de `Servidor`, com `descricao` e `reagir()`:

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
        return ResultadoServidor("Filtro de spam ativado", dano_hacker=3)
```

2. Adicione a imagem em `assets/imagens/` e registre a chave em `IMAGENS`, em `interface/config.py`.
3. Inclua o servidor na lista `FASES`, em `interface/jogo.py`.

### Ajustar o balanceamento

Os números ficam em poucos lugares: vida e ataque em `Personagem`, multiplicadores em cada `Time`, vida e defesa em cada servidor, e valores das ferramentas no catálogo. A variação aleatória (80% a 120%) está em `Batalha.aplicar_efeito`.

## Licença

Defina a licença do projeto antes de publicar (por exemplo MIT) e adicione um arquivo `LICENSE`.