# Protótipo de Grafo de Rede Social

Este projeto gera um grafo de rede social sintético no Neo4j e executa consultas de análise complexas.

## Pré-requisitos

1. **Python 3.8+**
2. **Banco de Dados Neo4j**: Você precisa de uma instância Neo4j em execução (Desktop, Sandbox ou Aura).

## Configuração

1. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   ```
2. Configure a Conexão com o Banco de Dados:

   * Abra `db_connection.py` ou defina as variáveis de ambiente:
     * `NEO4J_URI` (padrão: `bolt://localhost:7687`)
     * `NEO4J_USER` (padrão: `neo4j`)
     * `NEO4J_PASSWORD` (padrão: `password`)

## Funcionalidades

* **Dados Realistas**: Usa `Faker` (pt_BR) para gerar perfis de usuários e conteúdo.
* **Modelo de Grafo**:
  * Nós: `Usuario`, `Publicacao`, `Hashtag`
  * Relacionamentos: `SEGUE`, `PUBLICOU`, `CURTIU`, `MARCOU`
* **Performance**: Usa `UNWIND` para inserções em lote e índices para buscas rápidas.
* **Análise**:
  * Métricas de engajamento
  * Popularidade de conteúdo
  * Conexões "Desconexas" (Seguidores não recíprocos)
  * Detecção de comunidade baseada em interesses
  * Recomendações de amigos

# Modelo de Dados do Grafo (Neo4j)

Este documento descreve a estrutura de nós e relacionamentos do protótipo de rede social.

## Nós (Labels)

### 1. `Usuario`

Representa um usuário da plataforma.

* **Propriedades**:
  * `id` (String/UUID): Identificador único.
  * `nome` (String): Nome completo.
  * `nome_usuario` (String): Handle único (ex: @usuario).
  * `email` (String): Endereço de email.
  * `localizacao` (String): Cidade, País.
  * `criado_em` (DateTime): Data de criação da conta.

### 2. `Publicacao`

Representa um post feito por um usuário.

* **Propriedades**:
  * `id` (String/UUID): Identificador único.
  * `conteudo` (String): Texto do post.
  * `data_hora` (DateTime): Momento da publicação.

### 3. `Hashtag`

Representa um tópico ou categoria.

* **Propriedades**:
  * `nome` (String): O texto da tag (ex: "tecnologia").

---

## Relacionamentos (Tipos)

### 1. `(:Usuario)-[:SEGUE]->(:Usuario)`

* **Descrição**: Indica que o Usuário A segue o Usuário B.
* **Cardinalidade**: N:M (Muitos para Muitos).
* **Propriedades**: Nenhuma por enquanto (poderia ter `desde`).

### 2. `(:Usuario)-[:PUBLICOU]->(:Publicacao)`

* **Descrição**: Indica autoria. O Usuário criou a Publicação.
* **Cardinalidade**: 1:N (Um usuário faz muitos posts, um post tem um autor).

### 3. `(:Usuario)-[:CURTIU]->(:Publicacao)`

* **Descrição**: Indica engajamento leve.
* **Cardinalidade**: N:M.

### 4. `(:Publicacao)-[:MARCOU]->(:Hashtag)`

* **Descrição**: Classificação de conteúdo.
* **Cardinalidade**: N:M.

  ![1767464676938](image/README/image.png)

---

## Análise de Melhorias (Vínculos Adicionais)

Para enriquecer a análise de engajamento e comunidades, os seguintes vínculos são recomendados:

1. **`(:Publicacao)-[:MENCIONOU]->(:Usuario)`**

   * **Por que?**: Permite analisar influência direta. Se X menciona Y frequentemente, existe uma conexão forte, mesmo que não se sigam. Essencial para calcular "PageRank" de influência real.
2. **`(:Usuario)-[:COMENTOU]->(:Publicacao)`**

   * **Por que?**: O comentário é um sinal de engajamento muito mais forte que a curtida (`CURTIU`). Pode conter propriedades como `texto` e `data_hora`.
3. **`(:Usuario)-[:COMPARTILHOU]->(:Publicacao)`**

   * **Por que?**: Indica viralização.

Estas sugestões podem ser usadas para futuras implantações conforme o uso massivo da plataforma


## Uso

1. **Gerar Dados**:
   Execute o gerador para popular o banco de dados com usuários, posts e interações realistas.

   ```bash
   python data_generator.py
   ```

   *Nota: Este script configura restrições únicas e índices para performance.*
2. **Executar Análise**:
   Execute as consultas complexas para obter insights.

   ```bash
   python queries.py
   ```
