from dataclasses import dataclass, replace
import random
    
@dataclass(frozen=True)
class ResultadoTurno:
    ferramenta: str
    dano: float = 0
    ruido: float = 0
    cura: float = 0
    explorou_fraqueza: bool = False
    
class Batalha:
    ESCOLHENDO_FERRAMENTA = "escolhendo_ferramenta"
    TURNO_SERVIDOR = "turno_servidor"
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
    def hackeado(self):
        return self.__servidor.derrotado

    @property
    def descoberto(self):
        return self.__vida_hacker <= 0

    @property
    def venceu(self):
        return self.hackeado and not self.descoberto

    @property
    def terminou(self):
        return self.__etapa == self.FIM

    # ---- efeitos nas duas vidas ----
    def aplicar_efeito(self, dano_servidor=0, ruido=0, cura=0, fraqueza=None):
        INICIO_VARIACAO = 0.80
        FIM_VARIACAO = 1.20
        
        """Dano vai para o servidor; ruído tira vida do hacker; cura devolve vida ao hacker."""
        if dano_servidor < 0 or ruido < 0 or cura < 0:
            raise ValueError("Dano, ruído e cura não podem ser negativos.")

        dano_real, cura_real, ruido_real = 0, 0, 0
        if dano_servidor > 0:
            dano_real = self.__servidor.receber_dano(dano_servidor * random.uniform(INICIO_VARIACAO, FIM_VARIACAO), fraqueza)
        if cura > 0:
            cura_real = (cura * random.uniform(INICIO_VARIACAO, FIM_VARIACAO))
            self.__vida_hacker = min(self.__vida_hacker_max, self.__vida_hacker + cura_real)
        if ruido > 0:
            ruido_real = (ruido * random.uniform(INICIO_VARIACAO, FIM_VARIACAO))
            self.__vida_hacker = max(0, self.__vida_hacker - ruido_real)
        return dano_real, cura_real, ruido_real

    # ---- ação do servidor ----
    def turno_servidor(self):
        self.__exigir_etapa(self.TURNO_SERVIDOR, "Não é o turno do servidor.")
        reacao = self.__servidor.reagir()
        dano = self.__personagem.calcular_ruido(reacao.dano_hacker)
        reacao = replace(reacao, dano_hacker=dano)
        self.__vida_hacker = max(0, self.__vida_hacker - dano)

        if self.descoberto:
            self.__etapa = self.FIM
        else:
            self.__etapa = self.ESCOLHENDO_FERRAMENTA
        return reacao


    # ---- ferramenta ----
    def usar_ferramenta(self, ferramenta):
        self.__exigir_etapa(self.ESCOLHENDO_FERRAMENTA, "Agora não é o momento de escolher uma ferramenta.")
        mensagem = self.__aplicar_ferramenta(ferramenta)

        if self.hackeado or self.descoberto:
            self.__etapa = self.FIM
        else:
            self.__etapa = self.TURNO_SERVIDOR
        return mensagem

    def __aplicar_ferramenta(self, ferramenta):
        ruido = self.__personagem.calcular_ruido(ferramenta.danoSigilo)
        dano = cura = 0
        fraqueza = None

        if hasattr(ferramenta, "dano"):
            dano = self.__personagem.calcular_dano(ferramenta.dano)
            fraqueza = ferramenta.fraqueza
        elif hasattr(ferramenta, "defesa"):
            cura = ferramenta.defesa

        dano_real, cura_real, ruido_real = self.aplicar_efeito(dano_servidor=dano, ruido=ruido, cura=cura, fraqueza=fraqueza)

        return ResultadoTurno(
            ferramenta=ferramenta.nome,
            dano=dano_real,
            ruido=ruido_real,
            cura=cura_real,
            explorou_fraqueza=(fraqueza is not None and self.__servidor.tem_vulnerabilidade(fraqueza)),
        )

    def __exigir_etapa(self, etapa, mensagem):
        if self.__etapa != etapa:
            raise RuntimeError(mensagem)

    def resultado(self):
        if not self.terminou:
            return "Batalha em andamento."
        if self.descoberto:
            return "Você foi descoberto! Fim de jogo."
        return "Servidor hackeado! Você venceu."