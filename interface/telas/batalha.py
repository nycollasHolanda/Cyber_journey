import random
import pygame
import interface.config as config

from interface.telas.telas import (Tela, ListaOpcoes, foi_confirmacao, cor_do_time, tinta_do_time, tipo_da_ferramenta, cor_do_tipo, previa)
from interface.desenho import (desenhar_caixa, desenhar_coracao, desenhar_texto, desenhar_barra, desenhar_imagem, quebrar_texto, TextoDigitado)
from modelo.batalha import Batalha

# Batalha
class TelaBatalha(Tela):
    CAIXATERMINAL = pygame.Rect(160, 24, 256, 160)
    CAIXA = pygame.Rect(32, 214, 576, 254)

    def __init__(self, jogo, indice_fase, classe_servidor, chave_imagem):
        """Inicializa a tela da batalha com os dados da fase e do servidor."""
        super().__init__(jogo)
        self.__indice_fase = indice_fase
        self.__chave_imagem = chave_imagem
        self.__personagem = jogo.personagem
        self.__catalogo = jogo.catalogo
        self.__servidor = classe_servidor()
        self.__batalha = Batalha(self.__personagem, self.__servidor)

        self.__lista_ferramentas = ListaOpcoes(len(self.__catalogo), colunas=2)

        self.__hacker_exibida = float(self.__batalha.vida_hacker)
        self.__servidor_exibida = float(self.__batalha.vida_servidor)
        self.__tremor = 0.0
        self.__espera_fim = None
        self.__tempo = 0.0
        
        self.__mensagem = None
        self.__log = []
        self.__registrar(f"[*] conectado: {self.__servidor.nome}", config.CINZA)
        
        self.__mostrar(f"* {self.__servidor.nome} apareceu!\n* {self.__servidor.descricao}")
        
    # ciclo da tela

    def handle_events(self, eventos):
        """Processa os eventos recebidos pela tela e executa as ações correspondentes."""
        if self.__espera_fim is not None:
            return
        for evento in eventos:
            if self.__mensagem is not None:
                if foi_confirmacao(evento):
                    self.__avancar_mensagem()
                continue
            etapa = self.__batalha.etapa
            if etapa == Batalha.ESCOLHENDO_FERRAMENTA:
                if self.__lista_ferramentas.processar(evento, self._jogo) == "ok":
                    self.__usar_ferramenta()

    def update(self, dt):
        """Atualiza o estado da tela conforme o tempo decorrido."""
        self.__tempo += dt
        passo = 45 * dt
        self.__hacker_exibida = self.__aproximar(
            self.__hacker_exibida, self.__batalha.vida_hacker, passo)
        self.__servidor_exibida = self.__aproximar(
            self.__servidor_exibida, self.__batalha.vida_servidor, passo)
        self.__tremor = max(0.0, self.__tremor - dt)

        if self.__mensagem is not None:
            self.__mensagem.atualizar(dt)

        if self.__espera_fim is not None:
            self.__espera_fim -= dt
            pronto = (abs(self.__hacker_exibida - self.__batalha.vida_hacker) < 0.5 and
                      abs(self.__servidor_exibida - self.__batalha.vida_servidor) < 0.5)
            if self.__espera_fim <= 0 and pronto:
                self.__encerrar()

    def draw(self, tela):
        """Desenha os elementos visuais da tela."""
        rec = self._jogo.recursos
        self.__desenhar_topo(tela, rec)
        self.__desenhar_barra(tela, rec)
        desenhar_caixa(tela, self.CAIXATERMINAL)
        self.__desenhar_terminal(tela, rec)
        desenhar_caixa(tela, self.CAIXA)
        if self.__mensagem is not None:
            self.__desenhar_mensagem(tela, rec)
        elif self.__batalha.etapa == Batalha.ESCOLHENDO_FERRAMENTA:
            self.__desenhar_ferramentas(tela, rec)

    # ações do jogador

    def __mostrar(self, texto):
        """Exibe uma mensagem na área de texto da batalha."""
        fonte = self._jogo.recursos.fonte(config.TAM_NORMAL)
        self.__mensagem = TextoDigitado(texto, fonte, self.CAIXA.w - 32)

    def __registrar(self, texto, cor=config.VERDE):
        """Acrescenta uma linha ao histórico do terminal."""
        self.__log.append((texto, cor))
        del self.__log[:-50]          # guarda só as últimas 50

    def __registrar_resultado(self, ferramenta, resultado):
        comando = ferramenta.comando.format(alvo=self.__servidor.alvo)
        self.__registrar(f"$ {comando}", config.BRANCO)

        if resultado.explorou_fraqueza:
            self.__registrar("[+] vulneravel!", config.AMARELO)

        if hasattr(ferramenta, "dano"):
            self.__registrar(f"[+] dano ao alvo: {resultado.dano:.0f}")
        else:
            self.__registrar(f"[+] cura: {resultado.cura:.0f}")

        self.__registrar(f"[!] ruido gerado: {resultado.ruido:.0f}", config.VERMELHO)

    def __usar_ferramenta(self):
        """Aplica a ferramenta escolhida e apresenta o resultado ao jogador."""
        ferramenta = self.__catalogo[self.__lista_ferramentas.indice]
        resultado = self.__batalha.usar_ferramenta(ferramenta)
        if hasattr(ferramenta, "dano"):
            self.__tremor = 0.4
        texto = f"{resultado.ferramenta}: dano {resultado.dano:.0f} | cura {resultado.cura:.0f} | ruído {resultado.ruido:.0f}"
        self.__registrar_resultado(ferramenta, resultado)
        self.__mostrar("* " + texto)

    def __executar_turno_servidor(self):
        r = self.__batalha.turno_servidor()
        self.__registrar(f"[server] {r.mensagem}", config.VERMELHO_CLARO)
        if r.dano_hacker > 0:
            self.__registrar(f"[!] sigilo: -{r.dano_hacker:.0f}", config.VERMELHO_CLARO)
            self.__mostrar(f"* {r.mensagem}! Você perdeu {r.dano_hacker:.0F} de vida.")
        else:
            self.__mostrar(f"* {r.mensagem}!")

    def __avancar_mensagem(self):
        """Avança a sequência de mensagens exibidas durante a batalha."""
        if not self.__mensagem.completo:
            self.__mensagem.pular()
            return
        self.__mensagem = None
        if self.__batalha.terminou:
            self.__espera_fim = 1.0
        elif self.__batalha.etapa == Batalha.TURNO_SERVIDOR:
            self.__executar_turno_servidor()

    def __encerrar(self):
        """Finaliza a fase e encaminha o jogo para a tela de resultado."""
        self.__espera_fim = None
        if self.__batalha.venceu:
            self._jogo.concluir_fase(self.__indice_fase, self.__servidor.nome)
        else:
            self._jogo.perder_fase(self.__indice_fase, self.__batalha.resultado())

    # desenho

    def __desenhar_topo(self, tela, rec):
        """Desenha as informações principais da fase e do servidor."""
        pequena = rec.fonte(config.TAM_PEQUENA)
        time = self.__personagem.time

        # hacker (esquerda)
        desenhar_imagem(tela, rec, "hacker", pygame.Rect(44, 20, 104, 104), tinta_do_time(time))
        desenhar_texto(tela, self.__personagem.nome.upper(), pequena, config.BRANCO, 96, 130, centro=True)
        desenhar_texto(tela, time.nome, pequena, cor_do_time(time), 96, 146, centro=True)

        # servidor, treme quando o jogador causa dano
        deslocamento = random.randint(-3, 3) if self.__tremor > 0 else 0

        # informações do servidor (direita)
        x, y = 430, 12
        desenhar_imagem(tela, rec, self.__chave_imagem, pygame.Rect(x + deslocamento + 28, 20, 104, 104))

        # texto do servidor, centralizado sob a imagem
        centro = 510
        servidor = self.__servidor
        desenhar_texto(tela, servidor.nome.upper(), pequena, config.BRANCO, centro, 120, centro=True)
        desenhar_texto(tela, servidor.alvo, pequena, config.CINZA, centro, 136, centro=True)
        
    def __desenhar_barra(self, tela, rec):
        pequena = rec.fonte(config.TAM_PEQUENA)
        b = self.__batalha
        
        # Barra de vida do hacker
        desenhar_barra(tela, pygame.Rect(44, 172, 100, 15), self.__hacker_exibida, b.vida_hacker_max)
        desenhar_texto(tela, f"{round(self.__hacker_exibida)}/{b.vida_hacker_max}", pequena, config.BRANCO, 94, 192, centro=True)

        # Barra de vida do servidor
        desenhar_barra(tela, pygame.Rect(460, 162, 100, 15), self.__servidor_exibida, b.vida_servidor_max)
        desenhar_texto(tela, f"{round(self.__servidor_exibida)}/{b.vida_servidor_max}", pequena, config.BRANCO, 510, 182, centro=True)

        # Detalhes do servidor, abaixo da barra
        desenhar_texto(tela, f"DEFESA: {b.servidor.defesa}", pequena, config.AZUL, 510, 198, centro=True)

    def __desenhar_mensagem(self, tela, rec):
        """Desenha a mensagem atual apresentada ao jogador."""
        self.__mensagem.desenhar(tela, self.CAIXA.x + 16, self.CAIXA.y + 14)
        if self.__mensagem.completo and int(self.__tempo * 2) % 2 == 0:
            desenhar_texto(tela, "[Z]", rec.fonte(config.TAM_PEQUENA), config.CINZA, self.CAIXA.right - 16, self.CAIXA.bottom - 26, direita=True)

    def __desenhar_ferramentas(self, tela, rec):
        """Desenha as ferramentas disponíveis para a fase."""
        caixa = self.CAIXA
        fonte = rec.fonte(config.TAM_NORMAL)
        pequena = rec.fonte(config.TAM_PEQUENA)
        desenhar_texto(tela, "* Escolha uma ferramenta:", fonte, config.BRANCO, caixa.x + 16, caixa.y + 12)

        rects = []
        for i, ferramenta in enumerate(self.__catalogo):
            x = caixa.x + 16 + (i % 2) * 172
            y = caixa.y + 46 + (i // 2) * 34
            selecionada = (i == self.__lista_ferramentas.indice)
            if selecionada:
                desenhar_coracao(tela, x, y + 2)
            desenhar_texto(tela, ferramenta.nome.upper(), fonte,
                           config.AMARELO if selecionada else config.BRANCO, x + 22, y)
            rects.append(pygame.Rect(x, y - 2, 166, 28))
        self.__lista_ferramentas.definir_rects(rects)

        # detalhes da ferramenta selecionada
        ferramenta = self.__catalogo[self.__lista_ferramentas.indice]
        valor, ruido = previa(ferramenta, self.__personagem, self.__servidor)
        rotulo = "DANO" if hasattr(ferramenta, "dano") else "CURA"
        x0 = caixa.x + 16 + 2 * 172 + 8
        tela.fill(config.BRANCO, (x0 - 8, caixa.y + 44, 2, 168))
        y = caixa.y + 46
        desenhar_texto(tela, tipo_da_ferramenta(ferramenta), pequena, cor_do_tipo(ferramenta), x0 + 4, y)
        y += pequena.get_linesize() + 2
        desenhar_texto(tela, f"{rotulo}: ~{valor:.0f}", pequena, config.AMARELO, x0 + 4, y)
        y += pequena.get_linesize()
        desenhar_texto(tela, f"RUÍDO: ~{ruido:.0f}", pequena, config.VERMELHO_CLARO, x0 + 4, y)
        y += pequena.get_linesize() + 6
        for linha in quebrar_texto(ferramenta.descricao, pequena, caixa.right - 16 - x0 - 4):
            desenhar_texto(tela, linha, pequena, config.CINZA, x0 + 4, y)
            y += pequena.get_linesize()
            
    def __desenhar_terminal(self, tela, rec):
        """Desenha as últimas linhas do histórico dentro do terminal."""
        caixa = self.CAIXATERMINAL
        fonte = rec.fonte(config.TAM_PEQUENA)
        passo = fonte.get_linesize()

        linhas = []

        for texto, cor in self.__log:
            for pedaco in quebrar_texto(texto, fonte, caixa.w - 24):
                linhas.append((pedaco, cor))

        maximo = (caixa.h - 20) // passo
        for i, (linha, cor) in enumerate(linhas[-maximo:]):
            desenhar_texto(tela, linha, fonte, cor, caixa.x + 12, caixa.y + 10 + i * passo)

    @staticmethod
    def __aproximar(atual, alvo, passo):
        if atual < alvo:
            return min(alvo, atual + passo)
        if atual > alvo:
            return max(alvo, atual - passo)
        return atual