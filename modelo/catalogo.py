from modelo.ferramentas import FerramentasAtaque, FerramentasDefesa, FerramentasBruta
def criar_catalogo():
    # Devolve a lista de todas as ferramentas, na ordem em que aparecem na tela
    """Cria e retorna a lista de ferramentas disponíveis no jogo."""
    return [
        # Ataque
        FerramentasAtaque("SQLMap", "Detecta e explora as falhas de injeção de SQL.", 15, 15, comando="sqlmap -u {alvo} --dbs", fraqueza="sql_injection"),
        FerramentasAtaque("Phishing/SET", "Engana a vítima com mensagens falsas para roubar acessos.", 20, 12, comando="setoolkit --target {alvo}", fraqueza="senha_fraca"),

        # Força bruta
        FerramentasBruta("Hydra", "Testa muitas senhas em sequência contra um login.", 28, 22, comando="hydra -l admin {alvo}", fraqueza="senha_fraca"),
        FerramentasBruta("MetaSploit", "Encontra vulnerabilidades em sistemas, redes e aplicações.", 30, 25, comando='msfconsole -x "run {alvo}"', fraqueza="permissao_fraca"),

        # Defesa
        FerramentasDefesa( "ProxyChains", "Passa a conexão por vários servidores para esconder o seu IP.", 12, 5, comando="proxychains4 ssh {alvo}"),
        FerramentasDefesa( "Rede Tor", "Anonimiza a conexão em várias camadas e dificulta o rastreio.", 18, 8, comando="torify curl {alvo}"),
        FerramentasDefesa("Log Cleaner", "Apaga os registros (logs) das suas ações no servidor.", 15, 6, comando="shred -u /var/log/auth.log"),
        FerramentasDefesa( "VeraCrypt", "Criptografa tudo, diminui a chance de vazamento de dados.", 20, 15, comando="veracrypt -c /mnt/data"),
    ]
