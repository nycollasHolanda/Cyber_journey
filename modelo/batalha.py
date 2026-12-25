import random

class Batalha:
    ESCOLHENDO_FERRAMENTA = "escolhendo_ferramenta"
    FIM = "fim"

    def __init__(self, personagem, servidor):
        self.__personagem = personagem
        self.__servidor = servidor
        self.__vida_hacker_max = personagem.vida
        self.__vida_hacker = personagem.vida
        self.__etapa = self.ESCOLHENDO_FERRAMENTA

    # ---- acesso ----
    @property
    def personagem(self):
        return self.__personagem

    @property
    def servidor(self):
        return self.__servidor

    @property
    def vida_hacker(self):
        return self.__vida_hacker

    @property
    def vida_hacker_max(self):
        return self.__vida_hacker_max

    @property
    def vida_servidor(self):
        return self.__servidor.vida

    @property
    def vida_servidor_max(self):
        return self.__servidor.vida_maxima

    @property
    def etapa(self):
        return self.__etapa

    @property
    def hackeado(self):                    # sem parâmetro!
        return self.__servidor.derrotado

    @property
    def descoberto(self):
        return self.__vida_hacker <= 0

    @property
    def terminou(self):
        return self.__etapa == self.FIM

    @property
    def venceu(self):
        return self.hackeado

    # ---- efeitos nas duas vidas ----
    def aplicar_efeito(self, dano_servidor=0, ruido=0, cura=0, fraqueza=None):
        """Dano vai para o servidor; ruído tira vida do hacker; cura devolve vida ao hacker."""
        if dano_servidor < 0 or ruido < 0 or cura < 0:
            raise ValueError("Dano, ruído e cura não podem ser negativos.")

        dano_real = 0
        cura_real = 0
        if dano_servidor > 0:
            dano_real = self.__servidor.receber_dano(dano_servidor * random.uniform(0.80, 1.20), fraqueza)
        if cura > 0:
            cura_real = (cura * random.uniform(0.80, 1.20))
            self.__vida_hacker = min(self.__vida_hacker_max, self.__vida_hacker + cura_real)
        if ruido > 0:
            ruido_real = (ruido * random.uniform(0.80, 1.20))
            self.__vida_hacker = max(0, self.__vida_hacker - ruido_real)
        dados_finais = [dano_real, cura_real, ruido_real]
        return dados_finais

    # ---- ferramenta ----
    def usar_ferramenta(self, ferramenta):
        self.__exigir_etapa(self.ESCOLHENDO_FERRAMENTA, "Agora não é o momento de escolher uma ferramenta.")
        mensagem = self.__aplicar_ferramenta(ferramenta)

        if self.hackeado or self.descoberto:
            self.__etapa = self.FIM
        return mensagem

    def __aplicar_ferramenta(self, ferramenta):
        texto = ferramenta.usar()
        ruido = self.__personagem.calcular_ruido(ferramenta.danoSigilo)
        dano = cura = 0
        fraqueza = None

        if hasattr(ferramenta, "dano"):
            dano = self.__personagem.calcular_dano(ferramenta.dano)
            fraqueza = ferramenta.fraqueza
        elif hasattr(ferramenta, "defesa"):
            cura = ferramenta.defesa

        dados_finais = self.aplicar_efeito(dano_servidor=dano, ruido=ruido, cura=cura, fraqueza=fraqueza)
        if cura:
            return f"{texto} Cura: {dados_finais[1]:.0f} | Ruído: {dados_finais[2]:.0f}"
        return f"{texto} Dano: {dados_finais[0]:.0f} | Ruído: {dados_finais[2]:.0f}"

    def __exigir_etapa(self, etapa, mensagem):
        if self.__etapa != etapa:
            raise RuntimeError(mensagem)

    def resultado(self):
        if not self.terminou:
            return "Batalha em andamento."
        if self.hackeado:
            return "Servidor hackeado! Você venceu."
        return "Você foi descoberto! Fim de jogo."