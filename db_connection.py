from neo4j import GraphDatabase
import os

class ConexaoNeo4j:
    def __init__(self, uri, usuario, senha):
        self.driver = GraphDatabase.driver(uri, auth=(usuario, senha))

    def fechar(self):
        self.driver.close()

    def executar_consulta(self, query, parametros=None):
        with self.driver.session() as sessao:
            resultado = sessao.run(query, parametros)
            return [registro for registro in resultado]

    def executar_escrita(self, query, parametros=None):
        with self.driver.session() as sessao:
            sessao.execute_write(lambda tx: tx.run(query, parametros))

# Configuração Padrão
URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
USUARIO = os.getenv("NEO4J_USER", "neo4j")
SENHA = os.getenv("NEO4J_PASSWORD", "password")

def obter_conexao_bd():
    return ConexaoNeo4j(URI, USUARIO, SENHA)
