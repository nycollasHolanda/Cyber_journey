"""Tela de batalha (ferramentas + perguntas) e tela de resultado."""
import pygame

from modelo.batalha import Batalha
from modelo.catalogo import criar_catalogo
from interface.config import (AMBAR, AZUL, BRANCO, CINZA, FASES, LARANJA, LARGURA, PAINEL,
                    TIMES, VERDE, VERDE_ESCURO, VERMELHO)
from modelo.ferramentas import FerramentasBruta, FerramentasDefesa
from interface import (MenuVertical, Tela, criar_fonte, desenhar_painel, escrever,
                       quebrar_texto)

BARRA = pygame.Rect(60, 110, 840, 30)


def misturar(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def cor_barra(proporcao):
    """Vermelho (0) -> amarelo (0.5) -> verde (1)."""
    if proporcao < 0.5:
        return misturar(VERMELHO, AMBAR, proporcao * 2)
    return misturar(AMBAR, VERDE, (proporcao - 0.5) * 2)


def descrever_tipo(ferramenta):
    if isinstance(ferramenta, FerramentasDefesa):
        return "DEFESA", AZUL
    if isinstance(ferramenta, FerramentasBruta):
        return "FORÇA BRUTA", AMBAR
    return "ATAQUE", LARANJA


class TelaBatalha(Tela):
    VELOCIDADE_BARRA = 60  # unidades por segundo na animação
    DURACAO_POPUP = 1.4

    def __init__(self, jogo, batalha, nome, indice_time, numero_fase):
        super().__init__(jogo)
        self.__batalha = batalha
        self.__nome = nome
        self.__indice_time = indice_time
        self.__numero_fase = numero_fase
        self.__cor_time = TIMES[indice_time][1]
        self.__catalogo = criar_catalogo()
        self.__cartoes = [
            pygame.Rect(60 + (i % 4) * 214, 182 + (i // 4) * 132, 198, 118)
            for i in range(len(self.__catalogo))
        ]
        self.__selecionada = 0
        self.__opcao = 0
        self.__reacao = None      # pergunta na tela
        self.__resposta = None    # (escolhida, acertou, correta) depois de responder
        self.__aguardando = False  # esperando Enter para continuar
        self.__mensagem = "Escolha uma ferramenta para começar a invasão."
        self.__cor_mensagem = BRANCO
        self.__exibida = float(batalha.vida)
        self.__numero = batalha.numero_pergunta  # pergunta mostrada na barra
        self.__popups = []

    # ------------------------------------------------------------ eventos

    def tratar_evento(self, evento):
        if self.__aguardando:
            tecla = evento.type == pygame.KEYDOWN and evento.key in (
                pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)
            clique = evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1
            if tecla or clique:
                self._continuar()
        elif self.__batalha.etapa == Batalha.ESCOLHENDO_FERRAMENTA:
            self._evento_ferramentas(evento)
        elif self.__batalha.etapa == Batalha.RESPONDENDO_QUIZ:
            self._evento_quiz(evento)

    def _evento_ferramentas(self, evento):
        total = len(self.__catalogo)
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_LEFT:
                self.__selecionada = (self.__selecionada - 1) % total
            elif evento.key == pygame.K_RIGHT:
                self.__selecionada = (self.__selecionada + 1) % total
            elif evento.key == pygame.K_UP:
                self.__selecionada = (self.__selecionada - 4) % total
            elif evento.key == pygame.K_DOWN:
                self.__selecionada = (self.__selecionada + 4) % total
            elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._usar(self.__selecionada)
            elif pygame.K_1 <= evento.key < pygame.K_1 + total:
                self.__selecionada = evento.key - pygame.K_1
                self._usar(self.__selecionada)
        elif evento.type == pygame.MOUSEMOTION:
            for i, cartao in enumerate(self.__cartoes):
                if cartao.collidepoint(evento.pos):
                    self.__selecionada = i
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            for i, cartao in enumerate(self.__cartoes):
                if cartao.collidepoint(evento.pos):
                    self._usar(i)
                    break

    def _evento_quiz(self, evento):
        total = len(self.__reacao.opcoes)
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_UP:
                self.__opcao = (self.__opcao - 1) % total
            elif evento.key == pygame.K_DOWN:
                self.__opcao = (self.__opcao + 1) % total
            elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._responder(self.__opcao)
            elif pygame.K_1 <= evento.key < pygame.K_1 + total:
                self._responder(evento.key - pygame.K_1)
        elif evento.type == pygame.MOUSEMOTION:
            for i, retangulo in enumerate(self._retangulos_opcoes()):
                if retangulo.collidepoint(evento.pos):
                    self.__opcao = i
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            for i, retangulo in enumerate(self._retangulos_opcoes()):
                if retangulo.collidepoint(evento.pos):
                    self._responder(i)
                    break

    # -------------------------------------------------------------- ações

    def _usar(self, indice):
        antes = self.__batalha.vida
        self.__mensagem = self.__batalha.usar_ferramenta(self.__catalogo[indice])
        self.__cor_mensagem = BRANCO
        self._registrar_variacao(self.__batalha.vida - antes)
        if self.__batalha.terminou:
            self.__aguardando = True
        else:
            self.__reacao = self.__batalha.reacao_atual
            self.__numero = self.__batalha.numero_pergunta
            self.__opcao = 0

    def _responder(self, indice):
        reacao = self.__reacao
        correta = next(i for i in range(len(reacao.opcoes)) if reacao.verificar(i))
        antes = self.__batalha.vida
        acertou = self.__batalha.responder_quiz(indice)
        variacao = self.__batalha.vida - antes

        self.__resposta = (indice, acertou, correta)
        if acertou:
            self.__mensagem = f"Resposta certa! A barra avançou {variacao:.0f}."
            self.__cor_mensagem = VERDE
        else:
            self.__mensagem = f"Resposta errada. O ruído derrubou a barra em {abs(variacao):.0f}."
            self.__cor_mensagem = VERMELHO
        self._registrar_variacao(variacao)
        self.__aguardando = True

    def _continuar(self):
        self.__aguardando = False
        self.__resposta = None
        self.__reacao = None
        if self.__batalha.terminou:
            self._jogo.mostrar_resultado(self.__batalha, self.__nome,
                                         self.__indice_time, self.__numero_fase)
        else:
            self.__mensagem = "Escolha a próxima ferramenta."
            self.__cor_mensagem = BRANCO

    def _registrar_variacao(self, variacao):
        if round(variacao) == 0:
            return
        vida = max(0, min(Batalha.VIDA_MAXIMA, self.__batalha.vida))
        x = BARRA.x + BARRA.width * vida / Batalha.VIDA_MAXIMA
        self.__popups.append({
            "texto": f"{variacao:+.0f}",
            "cor": VERDE if variacao > 0 else VERMELHO,
            "x": min(max(x, 90), 870),
            "t": 0.0,
        })

    # ---------------------------------------------------------- animação

    def atualizar(self, dt):
        alvo = float(self.__batalha.vida)
        passo = self.VELOCIDADE_BARRA * dt
        if abs(alvo - self.__exibida) <= passo:
            self.__exibida = alvo
        else:
            self.__exibida += passo if alvo > self.__exibida else -passo
        for popup in self.__popups:
            popup["t"] += dt
        self.__popups = [p for p in self.__popups if p["t"] < self.DURACAO_POPUP]

    # ------------------------------------------------------------ desenho

    def desenhar(self, tela):
        self._desenhar_cabecalho(tela)
        self._desenhar_barra(tela)
        if self.__reacao is not None:
            self._desenhar_quiz(tela)
        else:
            self._desenhar_ferramentas(tela)
        self._desenhar_mensagem(tela)
        self._desenhar_popups(tela)

    def _desenhar_cabecalho(self, tela):
        servidor = self.__batalha.servidor
        personagem = self.__batalha.personagem
        escrever(tela, f"FASE {self.__numero_fase} - {servidor.nome}",
                 criar_fonte(22, True), VERDE, topo_esq=(60, 16))
        escrever(tela, servidor.descricao, criar_fonte(15), CINZA, topo_esq=(60, 46))
        escrever(tela, personagem.nome, criar_fonte(20, True), BRANCO,
                 topo_dir=(LARGURA - 60, 14))
        escrever(tela, personagem.time.nome, criar_fonte(15, True), self.__cor_time,
                 topo_dir=(LARGURA - 60, 44))
        pygame.draw.line(tela, VERDE_ESCURO, (60, 74), (LARGURA - 60, 74), 2)

    def _desenhar_barra(self, tela):
        valor = max(0.0, min(float(Batalha.VIDA_MAXIMA), self.__exibida))
        escrever(tela, "BARRA DE INVASÃO", criar_fonte(15, True), CINZA, topo_esq=(60, 84))
        escrever(tela, f"Pergunta {self.__numero}/{self.__batalha.total_perguntas}",
                 criar_fonte(15), CINZA, topo_dir=(BARRA.right, 84))

        pygame.draw.rect(tela, PAINEL, BARRA, border_radius=6)
        largura = int(BARRA.width * valor / Batalha.VIDA_MAXIMA)
        if largura > 0:
            pygame.draw.rect(tela, cor_barra(valor / Batalha.VIDA_MAXIMA),
                             (BARRA.x, BARRA.y, largura, BARRA.height), border_radius=6)
        pygame.draw.rect(tela, VERDE_ESCURO, BARRA, 2, border_radius=6)
        for marca in (25, 50, 75):
            x = BARRA.x + BARRA.width * marca // 100
            pygame.draw.line(tela, VERDE_ESCURO, (x, BARRA.bottom), (x, BARRA.bottom + 6), 2)

        texto = f"{valor:.0f} / {Batalha.VIDA_MAXIMA}"
        fonte = criar_fonte(18, True)
        escrever(tela, texto, fonte, (0, 0, 0), centro=(BARRA.centerx + 1, BARRA.centery + 1))
        escrever(tela, texto, fonte, BRANCO, centro=BARRA.center)
        escrever(tela, "0 = descoberto", criar_fonte(14), VERMELHO,
                 topo_esq=(BARRA.x, BARRA.bottom + 8))
        escrever(tela, f"{Batalha.VIDA_MAXIMA} = hackeado", criar_fonte(14), VERDE,
                 topo_dir=(BARRA.right, BARRA.bottom + 8))

    def _desenhar_ferramentas(self, tela):
        ativo = not self.__aguardando
        fonte_pequena = criar_fonte(15)
        for i, (ferramenta, retangulo) in enumerate(zip(self.__catalogo, self.__cartoes)):
            tipo, cor = descrever_tipo(ferramenta)
            avanco, ruido = self.__batalha.prever_ferramenta(ferramenta)
            escolhida = ativo and i == self.__selecionada
            desenhar_painel(tela, retangulo, cor if escolhida else VERDE_ESCURO,
                            3 if escolhida else 2)
            escrever(tela, str(i + 1), criar_fonte(14), CINZA,
                     topo_esq=(retangulo.x + 10, retangulo.y + 8))
            escrever(tela, tipo, criar_fonte(13, True), cor,
                     centro=(retangulo.centerx, retangulo.y + 18))
            escrever(tela, ferramenta.nome, criar_fonte(19, True),
                     BRANCO if ativo else CINZA, centro=(retangulo.centerx, retangulo.y + 46))
            escrever(tela, f"Avanço +{avanco:.0f}", fonte_pequena, VERDE,
                     topo_esq=(retangulo.x + 16, retangulo.y + 72))
            escrever(tela, f"Ruído  -{ruido:.0f}", fonte_pequena, VERMELHO,
                     topo_esq=(retangulo.x + 16, retangulo.y + 94))
        if ativo:
            painel = pygame.Rect(60, 446, 840, 40)
            desenhar_painel(tela, painel)
            escrever(tela, self.__catalogo[self.__selecionada].descricao,
                     criar_fonte(16), CINZA, topo_esq=(painel.x + 15, painel.y + 11))

    def _retangulos_opcoes(self):
        fonte = criar_fonte(17)
        retangulos, y = [], 292
        for opcao in self.__reacao.opcoes:
            linhas = quebrar_texto(opcao, fonte, 780)
            altura = 16 + 22 * len(linhas)
            retangulos.append(pygame.Rect(60, y, 840, altura))
            y += altura + 8
        return retangulos

    def _desenhar_quiz(self, tela):
        reacao = self.__reacao
        painel = pygame.Rect(60, 180, 840, 100)
        desenhar_painel(tela, painel, VERDE)
        y = painel.y + 10
        for linha in quebrar_texto(reacao.texto, criar_fonte(19), 810)[:4]:
            escrever(tela, linha, criar_fonte(19), BRANCO, topo_esq=(painel.x + 15, y))
            y += 24

        fonte = criar_fonte(17)
        for i, (opcao, retangulo) in enumerate(zip(reacao.opcoes, self._retangulos_opcoes())):
            fundo, borda, cor_texto = PAINEL, VERDE_ESCURO, BRANCO
            if self.__resposta is None:
                if i == self.__opcao:
                    fundo, borda = (0, 55, 32), VERDE
            else:
                escolhida, _, correta = self.__resposta
                if i == correta:
                    fundo, borda = (0, 70, 38), VERDE
                elif i == escolhida:
                    fundo, borda = (70, 18, 24), VERMELHO
                else:
                    cor_texto = CINZA
            pygame.draw.rect(tela, fundo, retangulo, border_radius=6)
            pygame.draw.rect(tela, borda, retangulo, 2, border_radius=6)
            escrever(tela, f"{i + 1}.", criar_fonte(17, True), VERDE,
                     topo_esq=(retangulo.x + 14, retangulo.y + 8))
            for k, linha in enumerate(quebrar_texto(opcao, fonte, 780)):
                escrever(tela, linha, fonte, cor_texto,
                         topo_esq=(retangulo.x + 46, retangulo.y + 8 + 22 * k))

    def _desenhar_mensagem(self, tela):
        painel = pygame.Rect(60, 496, 840, 68)
        desenhar_painel(tela, painel)
        y = painel.y + 10
        for linha in quebrar_texto(self.__mensagem, criar_fonte(17), 810)[:2]:
            escrever(tela, linha, criar_fonte(17), self.__cor_mensagem, topo_esq=(painel.x + 15, y))
            y += 24
        if self.__aguardando:
            dica = "Enter ou clique para continuar"
        elif self.__reacao is not None:
            dica = "Teclas 1-4, setas + Enter ou mouse para responder"
        else:
            dica = "Teclas 1-8, setas + Enter ou mouse para usar uma ferramenta"
        escrever(tela, dica, criar_fonte(14), CINZA, centro=(LARGURA // 2, 582))

    def _desenhar_popups(self, tela):
        fonte = criar_fonte(24, True)
        for popup in self.__popups:
            progresso = popup["t"] / self.DURACAO_POPUP
            imagem = fonte.render(popup["texto"], True, popup["cor"])
            imagem.set_alpha(int(255 * (1 - progresso)))
            tela.blit(imagem, imagem.get_rect(center=(popup["x"], 100 - 22 * progresso)))


class TelaResultado(Tela):
    def __init__(self, jogo, batalha, nome, indice_time, numero_fase):
        super().__init__(jogo)
        self.__batalha = batalha
        self.__ultima_fase = numero_fase >= len(FASES)

        opcoes = []
        if batalha.venceu and not self.__ultima_fase:
            opcoes.append(("Próxima fase",
                           lambda: jogo.iniciar_fase(nome, indice_time, numero_fase + 1)))
        opcoes.append(("Jogar de novo" if batalha.venceu else "Tentar de novo",
                       lambda: jogo.iniciar_fase(nome, indice_time, numero_fase)))
        opcoes.append(("Escolher alvo", lambda: jogo.ir_para_fases(nome, indice_time)))
        opcoes.append(("Menu principal", jogo.ir_para_menu))
        self.__lista = MenuVertical(opcoes, LARGURA // 2, 320)

        if batalha.venceu:
            self.__titulo, self.__cor = "SERVIDOR HACKEADO!", VERDE
        elif batalha.descoberto:
            self.__titulo, self.__cor = "VOCÊ FOI DESCOBERTO!", VERMELHO
        else:
            self.__titulo, self.__cor = "INVASÃO INCOMPLETA", AMBAR

    def tratar_evento(self, evento):
        self.__lista.tratar_evento(evento)

    def desenhar(self, tela):
        centro = LARGURA // 2
        fonte = criar_fonte(46, True)
        escrever(tela, self.__titulo, fonte, (20, 20, 20), centro=(centro + 3, 103))
        escrever(tela, self.__titulo, fonte, self.__cor, centro=(centro, 100))
        escrever(tela, self.__batalha.resultado(), criar_fonte(18), BRANCO, centro=(centro, 160))
        escrever(tela, f"Barra de invasão final: {self.__batalha.vida:.0f}/{Batalha.VIDA_MAXIMA}",
                 criar_fonte(16), CINZA, centro=(centro, 192))
        if self.__batalha.venceu and self.__ultima_fase:
            escrever(tela, "Parabéns! Você concluiu todas as fases.",
                     criar_fonte(20, True), VERDE, centro=(centro, 235))
        self.__lista.desenhar(tela)
