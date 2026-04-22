import csv
from datetime import datetime
import os


# =========================
# CLASSE JOGO
# =========================
class Jogo:
    def __init__(self, id, dados):
        self.id = id
        self.titulo = dados.get("title", "")
        self.console = dados.get("console", "")
        self.genero = dados.get("genre", "")
        self.publisher = dados.get("publisher", "")
        self.developer = dados.get("developer", "")
        self.release_date = dados.get("release_date", "")

        try:
            self.critic_score = float(dados.get("critic_score", 0))
        except:
            self.critic_score = 0

        try:
            self.total_sales = float(dados.get("total_sales", 0))
        except:
            self.total_sales = 0

    def __str__(self):
        return f"{self.id} | {self.titulo} | {self.genero} | {self.console} | Nota: {self.critic_score}"


# =========================
# FILA
# =========================
class FilaBacklog:
    def __init__(self):
        self.fila = []

    def enqueue(self, jogo):
        self.fila.append(jogo)

    def dequeue(self):
        if self.fila:
            return self.fila.pop(0)
        return None

    def mostrar(self):
        for j in self.fila:
            print(j)

    def tamanho(self):
        return len(self.fila)


# =========================
# PILHA
# =========================
class PilhaRecentes:
    def __init__(self):
        self.pilha = []
        self.limite = 20

    def push(self, jogo):
        if len(self.pilha) >= self.limite:
            self.pilha.pop(0)
        self.pilha.append(jogo)

    def topo(self):
        if self.pilha:
            return self.pilha[-1]

    def mostrar(self):
        for j in reversed(self.pilha):
            print(j)

    def tamanho(self):
        return len(self.pilha)


# =========================
# SESSÃO
# =========================
class SessaoJogo:
    def __init__(self, jogo, tempo, total):
        self.jogo = jogo
        self.tempo = tempo
        self.total = total
        self.data = datetime.now()

        if total < 2:
            self.status = "iniciado"
        elif total < 10:
            self.status = "em andamento"
        elif total < 20:
            self.status = "muito jogado"
        else:
            self.status = "concluído"


# =========================
# CLASSE PRINCIPAL
# =========================
class SteamPy:
    def __init__(self):
        self.catalogo = []
        self.jogos_dict = {}

        self.backlog = FilaBacklog()
        self.recentes = PilhaRecentes()

        self.historico = []
        self.tempo_total = {}

    # =========================
    # CARREGAR DATASET
    # =========================
    def carregar_jogos(self, arquivo):

        if not os.path.exists(arquivo):
            print("Arquivo não encontrado!")
            return

        with open(arquivo, encoding="latin-1") as f:
            leitor = csv.DictReader(f)

            for i, linha in enumerate(leitor):

                try:
                    titulo = str(linha.get("Name", "")).strip()
                    if not titulo:
                        continue

                    console = str(linha.get("Platform", "N/A")).strip()
                    genero = str(linha.get("Genre", "N/A")).strip()
                    publisher = str(linha.get("Publisher", "Desconhecido")).strip()

                    try:
                        critic_score = float(linha.get("Critic_Score") or 0)
                    except:
                        critic_score = 0

                    try:
                        total_sales = float(linha.get("Global_Sales") or 0)
                    except:
                        total_sales = 0

                    release_date = str(linha.get("Year") or "0")

                    dados = {
                        "title": titulo,
                        "console": console,
                        "genre": genero,
                        "publisher": publisher,
                        "developer": "Desconhecido",
                        "critic_score": critic_score,
                        "total_sales": total_sales,
                        "release_date": release_date
                    }

                    jogo = Jogo(i, dados)

                    self.catalogo.append(jogo)
                    self.jogos_dict[i] = jogo

                except:
                    continue

        print("Catálogo carregado:", len(self.catalogo), "jogos")

    # =========================
    # BUSCA
    # =========================
    def buscar(self, termo):
        resultados = [j for j in self.catalogo if termo.lower() in j.titulo.lower()]
        print("Encontrados:", len(resultados))
        for j in resultados[:20]:
            print(j)

    # =========================
    # FILTROS
    # =========================
    def filtrar_genero(self, genero):
        resultados = [j for j in self.catalogo if genero.lower() in j.genero.lower()]
        for j in resultados[:20]:
            print(j)

    # =========================
    # ORDENAÇÃO
    # =========================
    def ordenar(self, criterio):
        if criterio == "nota":
            lista = sorted(self.catalogo, key=lambda x: x.critic_score, reverse=True)
        elif criterio == "vendas":
            lista = sorted(self.catalogo, key=lambda x: x.total_sales, reverse=True)
        else:
            lista = sorted(self.catalogo, key=lambda x: x.titulo)

        for j in lista[:20]:
            print(j)

    # =========================
    # BACKLOG
    # =========================
    def adicionar_backlog(self, id):
        if id in self.jogos_dict:
            self.backlog.enqueue(self.jogos_dict[id])
            print("Adicionado!")

    def jogar_proximo(self):
        jogo = self.backlog.dequeue()
        if jogo:
            print("Jogando:", jogo.titulo)
            self.recentes.push(jogo)
            return jogo
        print("Backlog vazio!")

    # =========================
    # SESSÃO
    # =========================
    def registrar_sessao(self, jogo, tempo):

        if jogo is None:
            print("Inicie um jogo primeiro!")
            return

        if jogo.id not in self.tempo_total:
            self.tempo_total[jogo.id] = 0

        self.tempo_total[jogo.id] += tempo
        total = self.tempo_total[jogo.id]

        sessao = SessaoJogo(jogo, tempo, total)
        self.historico.append(sessao)

        print("Sessão registrada!")

    # =========================
    # HISTÓRICO
    # =========================
    def mostrar_historico(self):
        for s in self.historico:
            print(f"{s.jogo.titulo} | {s.tempo}h | total {s.total} | {s.status}")

    # =========================
    # RECOMENDAÇÃO
    # =========================
    def recomendar(self):

        contagem = {}

        for s in self.historico:
            g = s.jogo.genero
            contagem[g] = contagem.get(g, 0) + 1

        if not contagem:
            print("Sem dados suficientes!")
            return

        genero_fav = max(contagem, key=contagem.get)

        print("Recomendado baseado em:", genero_fav)

        for j in self.catalogo:
            if j.genero == genero_fav and j.critic_score >= 8:
                print(j)

    # =========================
    # DASHBOARD
    # =========================
    def dashboard(self):

        total_tempo = sum(self.tempo_total.values())

        print("\n===== DASHBOARD =====")
        print("Jogos:", len(self.catalogo))
        print("Backlog:", self.backlog.tamanho())
        print("Recentes:", self.recentes.tamanho())
        print("Sessões:", len(self.historico))
        print("Tempo total:", total_tempo)

    # =========================
    # MENU
    # =========================
    def menu(self):

        jogo_atual = None

        while True:
            print("""
1-Carregar CSV
2-Buscar
3-Filtrar gênero
4-Ordenar
5-Adicionar backlog
6-Ver backlog
7-Jogar próximo
8-Registrar sessão
9-Histórico
10-Recomendar
11-Dashboard
0-Sair
""")

            op = input("Opção: ")

            if op == "1":
                self.carregar_jogos("games.csv")

            elif op == "2":
                self.buscar(input("Nome: "))

            elif op == "3":
                self.filtrar_genero(input("Gênero: "))

            elif op == "4":
                self.ordenar(input("Critério: "))

            elif op == "5":
                self.adicionar_backlog(int(input("ID: ")))

            elif op == "6":
                self.backlog.mostrar()

            elif op == "7":
                jogo_atual = self.jogar_proximo()

            elif op == "8":
                tempo = float(input("Horas: "))
                self.registrar_sessao(jogo_atual, tempo)

            elif op == "9":
                self.mostrar_historico()

            elif op == "10":
                self.recomendar()

            elif op == "11":
                self.dashboard()

            elif op == "0":
                break


# =========================
# EXECUÇÃO
# =========================

app = SteamPy()
app.menu()