"""Constantes e configurações do Cyber_Journey."""
from servidores import ServidorArquivos, ServidorBanco, ServidorWeb
from time_personagem import BlueTeam, PurpleTeam, RedTeam

LARGURA, ALTURA, FPS = 960, 600, 60

FUNDO = (8, 12, 10)
PAINEL = (14, 24, 20)
VERDE = (0, 255, 120)
VERDE_ESCURO = (0, 110, 55)
BRANCO = (230, 240, 235)
CINZA = (130, 150, 140)
VERMELHO = (255, 70, 80)
AZUL = (70, 150, 255)
ROXO = (190, 100, 255)
LARANJA = (255, 130, 80)
AMBAR = (255, 200, 60)

# (classe do time, cor usada na interface)
TIMES = [(RedTeam, VERMELHO), (BlueTeam, AZUL), (PurpleTeam, ROXO)]

# Um servidor por fase (fase 1 = primeira posição)
FASES = [ServidorWeb, ServidorArquivos, ServidorBanco]
