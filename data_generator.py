import random
from faker import Faker
from db_connection import obter_conexao_bd
import time

fake = Faker('pt_BR')

# Configuração
NUM_USUARIOS = 1000
MAX_POSTS_POR_USUARIO = 10
MAX_CURTIDAS_POR_USUARIO = 20
MAX_SEGUIDORES_POR_USUARIO = 50
TAMANHO_LOTE = 500

def configurar_esquema(db):
    print("Configurando esquema (Índices e Restrições)...")
    queries = [
        "CREATE CONSTRAINT id_usuario IF NOT EXISTS FOR (u:Usuario) REQUIRE u.id IS UNIQUE",
        "CREATE INDEX nome_usuario IF NOT EXISTS FOR (u:Usuario) ON (u.nome_usuario)",
        "CREATE CONSTRAINT id_publicacao IF NOT EXISTS FOR (p:Publicacao) REQUIRE p.id IS UNIQUE",
        "CREATE CONSTRAINT nome_hashtag IF NOT EXISTS FOR (h:Hashtag) REQUIRE h.nome IS UNIQUE"
    ]
    for q in queries:
        db.executar_consulta(q)

def gerar_usuarios(db, num_usuarios):
    print(f"Gerando {num_usuarios} usuários...")
    usuarios = []
    for _ in range(num_usuarios):
        perfil = fake.profile()
        usuarios.append({
            "id": fake.uuid4(),
            "nome": perfil['name'],
            "nome_usuario": perfil['username'],
            "email": perfil['mail'],
            "localizacao": f"{fake.city()}, {fake.country()}",
            "criado_em": fake.date_time_between(start_date='-2y', end_date='now').isoformat()
        })
        
        if len(usuarios) >= TAMANHO_LOTE:
            db.executar_consulta("""
                UNWIND $users AS user
                MERGE (u:Usuario {id: user.id})
                SET u += user
            """, {"users": usuarios})
            usuarios = []
    
    if usuarios:
        db.executar_consulta("""
            UNWIND $users AS user
            MERGE (u:Usuario {id: user.id})
            SET u += user
        """, {"users": usuarios})
    print("Usuários gerados.")

def gerar_conteudo_e_interacoes(db):
    print("Gerando posts, hashtags e interações...")
    
    # Obter todos os IDs de usuários para criar links
    ids_usuarios = [registro["id"] for registro in db.executar_consulta("MATCH (u:Usuario) RETURN u.id AS id")]
    
    if not ids_usuarios:
        print("Nenhum usuário encontrado. Pulando geração de conteúdo.")
        return

    # 1. Gerar Posts e Hashtags
    lote_posts = []
    
    for uid in ids_usuarios:
        num_posts = random.randint(0, MAX_POSTS_POR_USUARIO)
        for _ in range(num_posts):
            post_id = fake.uuid4()
            conteudo = fake.text(max_nb_chars=140)
            tags = [palavra.replace(".", "") for palavra in conteudo.split() if palavra.startswith("#")]
            # Adicionar algumas hashtags aleatórias se não houver nenhuma
            if random.random() < 0.3:
                tags.append(fake.word())
            
            post = {
                "id": post_id,
                "conteudo": conteudo,
                "data_hora": fake.date_time_between(start_date='-1y', end_date='now').isoformat(),
                "id_usuario": uid,
                "hashtags": tags
            }
            lote_posts.append(post)
            
            if len(lote_posts) >= TAMANHO_LOTE:
                _salvar_posts(db, lote_posts)
                lote_posts = []

    if lote_posts:
        _salvar_posts(db, lote_posts)
    
    print("Posts e Hashtags gerados.")

    # 2. Gerar Seguidores (Direcionado, potencialmente não recíproco)
    print("Gerando grafo social (Seguidores)...")
    lote_seguidores = []
    for uid in ids_usuarios:
        # Selecionar aleatoriamente usuários para seguir
        num_seguidores = random.randint(0, MAX_SEGUIDORES_POR_USUARIO)
        alvos = random.sample(ids_usuarios, min(num_seguidores, len(ids_usuarios)))
        
        for alvo_id in alvos:
            if uid == alvo_id: continue
            
            lote_seguidores.append({"seguidor": uid, "seguido": alvo_id})
            
            if len(lote_seguidores) >= TAMANHO_LOTE:
                db.executar_consulta("""
                    UNWIND $batch AS row
                    MATCH (u1:Usuario {id: row.seguidor})
                    MATCH (u2:Usuario {id: row.seguido})
                    MERGE (u1)-[:SEGUE]->(u2)
                """, {"batch": lote_seguidores})
                lote_seguidores = []

    if lote_seguidores:
        db.executar_consulta("""
            UNWIND $batch AS row
            MATCH (u1:Usuario {id: row.seguidor})
            MATCH (u2:Usuario {id: row.seguido})
            MERGE (u1)-[:SEGUE]->(u2)
        """, {"batch": lote_seguidores})

    # 3. Gerar Curtidas
    print("Gerando Curtidas...")
    # Buscar todos os IDs de posts
    ids_posts = [registro["id"] for registro in db.executar_consulta("MATCH (p:Publicacao) RETURN p.id AS id")]
    
    lote_curtidas = []
    for uid in ids_usuarios:
        num_curtidas = random.randint(0, MAX_CURTIDAS_POR_USUARIO)
        posts_curtidos = random.sample(ids_posts, min(num_curtidas, len(ids_posts)))
        
        for pid in posts_curtidos:
            lote_curtidas.append({"id_usuario": uid, "id_publicacao": pid})
            
            if len(lote_curtidas) >= TAMANHO_LOTE:
                db.executar_consulta("""
                    UNWIND $batch AS row
                    MATCH (u:Usuario {id: row.id_usuario})
                    MATCH (p:Publicacao {id: row.id_publicacao})
                    MERGE (u)-[:CURTIU]->(p)
                """, {"batch": lote_curtidas})
                lote_curtidas = []

    if lote_curtidas:
        db.executar_consulta("""
            UNWIND $batch AS row
            MATCH (u:Usuario {id: row.id_usuario})
            MATCH (p:Publicacao {id: row.id_publicacao})
            MERGE (u)-[:CURTIU]->(p)
        """, {"batch": lote_curtidas})

def _salvar_posts(db, lote):
    # Criar Posts e relacionamentos com Usuário
    db.executar_consulta("""
        UNWIND $batch AS row
        MATCH (u:Usuario {id: row.id_usuario})
        MERGE (p:Publicacao {id: row.id})
        SET p.conteudo = row.conteudo, p.data_hora = row.data_hora
        MERGE (u)-[:PUBLICOU]->(p)
    """, {"batch": lote})
    
    # Lidar com Hashtags
    # Isso é um pouco mais complexo para fazer em lote de uma vez,
    # então faremos uma segunda passagem para tags dentro do lote
    db.executar_consulta("""
        UNWIND $batch AS row
        WITH row
        UNWIND row.hashtags AS tag
        MERGE (h:Hashtag {nome: tag})
        WITH row, h
        MATCH (p:Publicacao {id: row.id})
        MERGE (p)-[:MARCOU]->(h)
    """, {"batch": lote})

def main():
    db = obter_conexao_bd()
    try:
        inicio = time.time()
        configurar_esquema(db)
        gerar_usuarios(db, NUM_USUARIOS)
        gerar_conteudo_e_interacoes(db)
        print(f"Geração de dados concluída em {time.time() - inicio:.2f} segundos.")
    finally:
        db.fechar()

if __name__ == "__main__":
    main()
