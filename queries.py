from db_connection import obter_conexao_bd

def executar_consultas():
    db = obter_conexao_bd()
    try:
        print("\n--- 1. Top 5 Usuários por Engajamento (Mais Curtidas Recebidas) ---")
        query1 = """
        MATCH (u:Usuario)-[:PUBLICOU]->(p:Publicacao)<-[:CURTIU]-(liker:Usuario)
        RETURN u.nome_usuario, count(liker) as total_curtidas
        ORDER BY total_curtidas DESC
        LIMIT 5
        """
        resultados = db.executar_consulta(query1)
        for r in resultados:
            print(f"Usuário: {r['u.nome_usuario']}, Curtidas: {r['total_curtidas']}")

        print("\n--- 2. Hashtags Mais Populares ---")
        query2 = """
        MATCH (p:Publicacao)-[:MARCOU]->(h:Hashtag)
        RETURN h.nome, count(p) as contagem_uso
        ORDER BY contagem_uso DESC
        LIMIT 5
        """
        resultados = db.executar_consulta(query2)
        for r in resultados:
            print(f"Hashtag: #{r['h.nome']}, Usos: {r['contagem_uso']}")

        print("\n--- 3. Encontrar Conexões 'Desconexas' (Seguidores não recíprocos) ---")
        # X segue Y, mas Y não segue X
        query3 = """
        MATCH (x:Usuario)-[:SEGUE]->(y:Usuario)
        WHERE NOT (y)-[:SEGUE]->(x)
        RETURN x.nome_usuario AS Seguidor, y.nome_usuario AS Seguido
        LIMIT 5
        """
        resultados = db.executar_consulta(query3)
        for r in resultados:
            print(f"{r['Seguidor']} segue {r['Seguido']} (mas não é seguido de volta)")

        print("\n--- 4. Detecção de Comunidade (Usuários interagindo com hashtags similares) ---")
        # Usuários que postaram sobre a mesma hashtag
        query4 = """
        MATCH (u1:Usuario)-[:PUBLICOU]->(:Publicacao)-[:MARCOU]->(h:Hashtag)<-[:MARCOU]-(:Publicacao)<-[:PUBLICOU]-(u2:Usuario)
        WHERE u1.id < u2.id
        RETURN h.nome AS Topico, collect(DISTINCT u1.nome_usuario)[0..3] as Amostra_Usuarios, count(DISTINCT u1) as Contagem_Usuarios
        ORDER BY Contagem_Usuarios DESC
        LIMIT 3
        """
        resultados = db.executar_consulta(query4)
        for r in resultados:
            print(f"Tópico: #{r['Topico']}, Usuários: {r['Contagem_Usuarios']}, Amostra: {r['Amostra_Usuarios']}")

        print("\n--- 5. Recomendação: Quem seguir? (Amigos de Amigos) ---")
        # Recomendar usuários que meus amigos seguem, mas eu ainda não sigo
        query5 = """
        MATCH (u:Usuario)-[:SEGUE]->(friend:Usuario)-[:SEGUE]->(fof:Usuario)
        WHERE NOT (u)-[:SEGUE]->(fof) AND u.id <> fof.id
        WITH u, fof, count(friend) as amigos_em_comum
        ORDER BY amigos_em_comum DESC
        RETURN u.nome_usuario AS Usuario, fof.nome_usuario AS Recomendado, amigos_em_comum
        LIMIT 5
        """
        resultados = db.executar_consulta(query5)
        for r in resultados:
            print(f"Para {r['Usuario']}, recomendar {r['Recomendado']} ({r['amigos_em_comum']} amigos em comum)")

    finally:
        db.fechar()

if __name__ == "__main__":
    executar_consultas()
