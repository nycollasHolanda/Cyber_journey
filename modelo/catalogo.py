from modelo.ferramentas import FerramentasAtaque, FerramentasDefesa, FerramentasBruta

class Catalogo:
    def __init__(self, ferramentas=()):
        self.__ferramentas = list(ferramentas)

    def adicionar(self, ferramenta):
        self.__ferramentas.append(ferramenta)

    def por_tipo(self, tipo):
        return [f for f in self.__ferramentas if isinstance(f, tipo)]

    def __len__(self):
        return len(self.__ferramentas)

    def __getitem__(self, indice):
        return self.__ferramentas[indice]

    def __iter__(self):
        return iter(self.__ferramentas)

    @classmethod
    def padrao(cls):
        return cls([
            # Ataque
            FerramentasAtaque("SQLMap", "Detecta e explora as falhas de injeção de SQL.", 15, 8, comando="sqlmap -u {alvo} --dbs", fraqueza="sql_injection"),
            FerramentasAtaque("Phishing/SET", "Engana a vítima com mensagens falsas para roubar acessos.", 20, 6, comando="setoolkit --target {alvo}", fraqueza="senha_fraca"),
    
            # Força bruta
            FerramentasBruta("Hydra", "Testa muitas senhas em sequência contra um login.", 28, 11, comando="hydra -l admin {alvo}", fraqueza="senha_fraca"),
            FerramentasBruta("MetaSploit", "Encontra vulnerabilidades em sistemas, redes e aplicações.", 30, 12, comando='msfconsole -x "run {alvo}"', fraqueza="permissao_fraca"),
    
            # Defesa
            FerramentasDefesa( "ProxyChains", "Passa a conexão por vários servidores para esconder o seu IP.", 20, 4, comando="proxychains4 ssh {alvo}"),
            FerramentasDefesa( "Rede Tor", "Anonimiza a conexão em várias camadas e dificulta o rastreio.", 28, 6, comando="torify curl {alvo}"),
            FerramentasDefesa("Log Cleaner", "Apaga os registros (logs) das suas ações no servidor.", 25, 5, comando="shred -u /var/log/auth.log"),
            FerramentasDefesa( "VeraCrypt", "Criptografa tudo, diminui a chance de vazamento de dados.", 35, 10, comando="veracrypt -c /mnt/data"),
        ])