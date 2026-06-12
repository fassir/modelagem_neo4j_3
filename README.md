<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:1F9BD4,50:2E75B6,100:16265F&height=200&section=header&text=Rede%20Social%20em%20Grafo&fontSize=52&fontColor=ffffff&fontAlignY=38&desc=Prot%C3%B3tipo%20de%20Rede%20Social%20com%20Neo4j%20%2B%20An%C3%A1lise%20de%20Comunidades&descAlignY=58&descSize=18&animation=fadeIn" />

<br/>

![Neo4j](https://img.shields.io/badge/Neo4j-Graph%20Database-008CC1?style=for-the-badge&logo=neo4j&logoColor=white)
![Python](https://img.shields.io/badge/Python-Faker%20pt__BR-FFD43B?style=for-the-badge&logo=python&logoColor=blue)
![Cypher](https://img.shields.io/badge/Cypher-UNWIND%20Batch-4DB33D?style=for-the-badge&logo=neo4j&logoColor=white)

[![Faker](https://img.shields.io/badge/Faker-pt__BR-blueviolet?style=flat-square)]()
[![Análise](https://img.shields.io/badge/Análise-Comunidades-orange?style=flat-square)]()
[![Status](https://img.shields.io/badge/Status-Ativo-brightgreen?style=flat-square)]()
[![Author](https://img.shields.io/badge/Autor-Fabio%20Piassi-0A66C2?style=flat-square&logo=linkedin)](https://linkedin.com/in/fabio-piassi)

</div>

---

## 🌐 Sobre o Projeto

**modelagem_neo4j_3** é um protótipo de **rede social completo** implementado sobre um banco de dados de grafos Neo4j. O projeto utiliza dados sintéticos gerados com **Faker (pt_BR)** para simular usuários brasileiros, publicações e interações reais, demonstrando o poder dos grafos para modelar e analisar estruturas sociais complexas.

Destaca-se pelo uso de **inserções em lote com UNWIND**, análise de engajamento, detecção de comunidades e algoritmos de recomendação de amizades.

> "Redes sociais são grafos por natureza — modelá-las em Neo4j revela conexões, comunidades e influenciadores invisíveis em bancos relacionais."

---

## 🗺️ Modelo de Grafo da Rede Social

```
        ┌────────────────────────────────────────────────────┐
        │              GRAFO DA REDE SOCIAL                  │
        └────────────────────────────────────────────────────┘

    [SEGUE]              [CURTIU]            [MARCOU]
Usuario ──────► Usuario    │                   │
   │                       │                   │
   │ [PUBLICOU]            ▼                   ▼
   └──────────► Publicacao ────────────────► Hashtag


  ┌──────────────────────────────────────────────────────┐
  │  NÓS:           Usuario, Publicacao, Hashtag         │
  │  RELACIONAMENTOS:                                    │
  │    • SEGUE      (Usuario → Usuario)                  │
  │    • PUBLICOU   (Usuario → Publicacao)               │
  │    • CURTIU     (Usuario → Publicacao)               │
  │    • MARCOU     (Publicacao → Hashtag)               │
  └──────────────────────────────────────────────────────┘
```

---

## 📁 Estrutura do Projeto

```
modelagem_neo4j_3/
├── data_generator.py    # Gerador de dados sintéticos com Faker (pt_BR)
├── db_connection.py     # Gerenciamento de conexão Neo4j (neo4j driver)
├── queries.py           # Queries Cypher para análises e recomendações
└── requirements.txt     # Dependências Python
```

---

<div align="center">

## 🛠️ Stack Tecnológico

[![skillicons](https://skillicons.dev/icons?i=python,docker&theme=dark)](https://skillicons.dev)

**+ Neo4j · Cypher · Faker (pt_BR)**

</div>

---

## 🐍 Geração de Dados Sintéticos — Faker pt_BR

<details>
<summary>📋 data_generator.py — Usuários e Publicações Brasileiros</summary>

```python
from faker import Faker
from neo4j import GraphDatabase
import random

fake = Faker('pt_BR')  # Dados 100% em português brasileiro

HASHTAGS_POPULARES = [
    "#brasil", "#tecnologia", "#python", "#futebol",
    "#musica", "#viagem", "#comida", "#neo4j", "#grafos"
]

def gerar_usuarios(quantidade: int) -> list[dict]:
    """Gera usuários sintéticos com dados brasileiros."""
    return [{
        "id": i,
        "nome": fake.name(),
        "username": fake.user_name(),
        "email": fake.email(),
        "cidade": fake.city(),
        "estado": fake.state_abbr(),
        "bio": fake.sentence(nb_words=10),
        "criado_em": fake.date_between(
            start_date="-3y", end_date="today"
        ).isoformat()
    } for i in range(1, quantidade + 1)]

def gerar_publicacoes(usuarios: list, media_por_usuario: int = 5) -> list[dict]:
    """Gera publicações com hashtags aleatórias."""
    publicacoes = []
    pub_id = 1
    for usuario in usuarios:
        num_posts = random.randint(1, media_por_usuario * 2)
        for _ in range(num_posts):
            hashtags = random.sample(HASHTAGS_POPULARES, k=random.randint(1, 4))
            publicacoes.append({
                "id": pub_id,
                "usuario_id": usuario["id"],
                "conteudo": fake.paragraph(nb_sentences=3),
                "curtidas": random.randint(0, 500),
                "hashtags": hashtags,
                "criado_em": fake.date_time_this_year().isoformat()
            })
            pub_id += 1
    return publicacoes
```

</details>

---

## ⚙️ Conexão com Neo4j

<details>
<summary>🔌 db_connection.py — Driver Neo4j com Context Manager</summary>

```python
from neo4j import GraphDatabase
from contextlib import contextmanager

class Neo4jConnection:
    def __init__(self, uri: str, user: str, password: str):
        self._driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self):
        self._driver.close()

    @contextmanager
    def session(self, **kwargs):
        with self._driver.session(**kwargs) as session:
            yield session

    def executar_em_lote(self, query: str, dados: list[dict],
                         tamanho_lote: int = 500):
        """Insere dados em lotes para máxima performance."""
        with self.session() as s:
            for i in range(0, len(dados), tamanho_lote):
                lote = dados[i:i + tamanho_lote]
                s.run(query, dados=lote)
                print(f"[OK] Lote {i//tamanho_lote + 1}: {len(lote)} registros")

# Uso:
conn = Neo4jConnection(
    uri="bolt://localhost:7687",
    user="neo4j",
    password="senha123"
)
```

</details>

---

## 🔵 Cypher — Inserções em Lote com UNWIND

<details>
<summary>⚡ Inserção de Usuários em Lote</summary>

```cypher
// UNWIND para inserção de alta performance
// Evita N queries individuais — envia tudo de uma vez

UNWIND $dados AS row
MERGE (u:Usuario {id: row.id})
  ON CREATE SET
    u.nome       = row.nome,
    u.username   = row.username,
    u.email      = row.email,
    u.cidade     = row.cidade,
    u.estado     = row.estado,
    u.bio        = row.bio,
    u.criado_em  = datetime(row.criado_em);
```

</details>

<details>
<summary>📝 Inserção de Publicações e Hashtags</summary>

```cypher
UNWIND $dados AS row
MATCH (u:Usuario {id: row.usuario_id})
CREATE (p:Publicacao {
    id:        row.id,
    conteudo:  row.conteudo,
    curtidas:  row.curtidas,
    criado_em: datetime(row.criado_em)
})
MERGE (u)-[:PUBLICOU]->(p)

// Hashtags com UNWIND aninhado
WITH p, row.hashtags AS tags
UNWIND tags AS tag
MERGE (h:Hashtag {nome: tag})
MERGE (p)-[:MARCOU]->(h);
```

</details>

---

## 📊 Análises Implementadas

<details>
<summary>🔍 queries.py — Análises Completas do Grafo Social</summary>

```cypher
// 1. MÉTRICAS DE ENGAJAMENTO por usuário
MATCH (u:Usuario)-[:PUBLICOU]->(p:Publicacao)
RETURN u.nome,
       count(p)           AS total_posts,
       sum(p.curtidas)    AS total_curtidas,
       avg(p.curtidas)    AS media_curtidas_post
ORDER BY total_curtidas DESC
LIMIT 10;

// 2. POPULARIDADE — Top influenciadores (mais seguidos)
MATCH (u:Usuario)<-[:SEGUE]-(seguidor:Usuario)
RETURN u.nome, u.username,
       count(seguidor) AS total_seguidores
ORDER BY total_seguidores DESC
LIMIT 10;

// 3. CONEXÕES NÃO RECÍPROCAS (A segue B mas B não segue A)
MATCH (a:Usuario)-[:SEGUE]->(b:Usuario)
WHERE NOT (b)-[:SEGUE]->(a)
RETURN a.nome AS quem_segue,
       b.nome AS seguido,
       "Não segue de volta" AS status;

// 4. DETECÇÃO DE COMUNIDADE — Amigos em comum
MATCH (u1:Usuario)-[:SEGUE]->(comum:Usuario)<-[:SEGUE]-(u2:Usuario)
WHERE u1 <> u2 AND NOT (u1)-[:SEGUE]->(u2)
RETURN u1.nome, u2.nome,
       count(comum) AS amigos_em_comum
ORDER BY amigos_em_comum DESC
LIMIT 20;

// 5. RECOMENDAÇÃO DE AMIGOS (baseado em rede)
MATCH (eu:Usuario {username: $username})-[:SEGUE]->(amigo)-[:SEGUE]->(sugestao)
WHERE NOT (eu)-[:SEGUE]->(sugestao) AND sugestao <> eu
RETURN sugestao.nome, sugestao.username,
       count(amigo) AS conexoes_em_comum
ORDER BY conexoes_em_comum DESC
LIMIT 5;

// 6. HASHTAGS MAIS POPULARES (engajamento)
MATCH (h:Hashtag)<-[:MARCOU]-(p:Publicacao)
RETURN h.nome, count(p) AS posts, sum(p.curtidas) AS curtidas_totais
ORDER BY curtidas_totais DESC
LIMIT 10;
```

</details>

---

## 🚀 Configuração e Execução

### Pré-requisitos

- Python 3.11+
- Neo4j 5.x (Desktop, AuraDB ou Docker)

### Instalação

```bash
# 1. Clone o repositório
git clone https://github.com/fassir/modelagem_neo4j_3.git
cd modelagem_neo4j_3

# 2. Crie ambiente virtual
python -m venv venv && source venv/bin/activate

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Suba Neo4j via Docker
docker run -d \
  --name neo4j-rede-social \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/senha123 \
  neo4j:5-community

# 5. Gere e importe os dados
python data_generator.py

# 6. Execute as análises
python queries.py
```

### requirements.txt

```txt
neo4j>=5.0.0
faker>=20.0.0
```

---

## 📈 Exemplo de Análise — Top Influenciadores

```
╔════════════════════════════════════════════════════════╗
║          TOP INFLUENCIADORES DA REDE SOCIAL            ║
╠═══╦═══════════════════╦═════════════╦══════════════════╣
║ # ║ Usuário            ║ Seguidores  ║ Total Curtidas   ║
╠═══╬═══════════════════╬═════════════╬══════════════════╣
║ 1 ║ @joao_silva        ║     2.847   ║     142.390      ║
║ 2 ║ @maria_souza       ║     2.133   ║     105.670      ║
║ 3 ║ @pedro_tech        ║     1.891   ║      89.230      ║
║ 4 ║ @ana_garcia        ║     1.654   ║      72.100      ║
║ 5 ║ @carlos_dev        ║     1.429   ║      63.850      ║
╚═══╩═══════════════════╩═════════════╩══════════════════╝
```

---

## 💡 Por que Grafos para Redes Sociais?

| Operação | SQL Relacional | Neo4j (Grafos) |
|---|---|---|
| Amigos de amigos (2° grau) | JOINs complexos | 1 query simples |
| Detecção de comunidades | Algoritmos externos | GDS nativo |
| Caminho mais curto | Ineficiente | `shortestPath()` |
| Recomendação de amigos | N JOINs | Traversal direto |
| Influenciadores | COUNT + ORDER | `degree()` built-in |

---

<div align="center">

## 👤 Autor

**Fabio Piassi**

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Fabio%20Piassi-0A66C2?style=for-the-badge&logo=linkedin)](https://linkedin.com/in/fabio-piassi)
[![GitHub](https://img.shields.io/badge/GitHub-fassir-181717?style=for-the-badge&logo=github)](https://github.com/fassir)

*Engenheiro de Dados | Graph Databases | Neo4j | Análise de Redes Sociais*

</div>

---

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:16265F,50:2E75B6,100:1F9BD4&height=120&section=footer" />
