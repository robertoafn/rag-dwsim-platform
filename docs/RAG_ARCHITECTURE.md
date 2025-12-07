# Arquitectura RAG - Grandes Hitos de la Ciencia

## 🏗️ Visión General

Sistema **Hybrid GraphRAG** que combina búsqueda vectorial semántica con navegación de grafo estructural para consultas científicas avanzadas.

```
┌─────────────────────────────────────────────────────────────┐
│                   VS Code Extension                         │
│              Chat Participant @ciencia                      │
│     (TypeScript - Chat API + Slash Commands)               │
└───────────────────┬─────────────────────────────────────────┘
                    │ JSON RPC
                    ▼
┌─────────────────────────────────────────────────────────────┐
│              Query Engine (Python)                          │
│           Hybrid Retrieval + Re-ranking                     │
└───────────┬─────────────────────────┬───────────────────────┘
            │                         │
            ▼                         ▼
  ┌─────────────────┐       ┌─────────────────┐
  │ Vector Retriever│       │ Graph Retriever │
  │   (ChromaDB)    │       │ (Knowledge Graph)│
  │  LlamaIndex     │       │   Kuzu / JSON    │
  └─────────────────┘       └─────────────────┘
            │                         │
            ▼                         ▼
  ┌─────────────────┐       ┌─────────────────┐
  │ Vector Index    │       │ Graph Database  │
  │ • Embeddings    │       │ • Nodes         │
  │ • Chunks (512)  │       │ • Edges         │
  │ • Metadata      │       │ • Properties    │
  └─────────────────┘       └─────────────────┘
```

---

## 📊 Componentes del Sistema

### 1. **Data Layer** - Capa de Datos

**Archivo**: `rag_setup.py`

**Responsabilidades**:
- Configuración centralizada del sistema RAG
- Carga de datasets (Nobel, descubrimientos, médicos, ThermoML)
- Validación de directorios e índices
- Gestión de configuración de embeddings

**Datasets Procesados**:
- `nobel_laureates_complete.json` - 660+ laureados
- `discoveries_complete.json` - 1000+ descubrimientos
- `medical_discoveries_complete.json` - 395+ artículos
- `nobel_elements.json` - Elementos químicos
- `ThermoML.v2020-09-30/` - 11,923 datasets termofísicos

**Configuración**:
```python
RAGConfig:
  - base_dir: Path al proyecto
  - data_dir: data/
  - index_dir: data/rag/indexes/
  - embedding_model: sentence-transformers/all-MiniLM-L6-v2
  - vector_db_type: chromadb
  - graph_db_type: kuzu
  - chunk_size: 512
  - chunk_overlap: 50
```

---

### 2. **Graph Layer** - Capa de Grafo

**Archivo**: `graph_builder.py`

**Responsabilidades**:
- Construcción del grafo de conocimiento
- Modelado de entidades como nodos
- Creación de relaciones (aristas)
- Exportación a JSON/KuzuDB

**Tipos de Nodos**:
- `nobel_laureate` - Laureados Nobel
- `discovery` - Descubrimientos científicos
- `chemical_element` - Elementos químicos
- `medical_article` - Artículos médicos
- `nobel_prize` - Premios Nobel

**Tipos de Relaciones**:
- `ganó_premio` - Laureado → Premio
- `descubrió` - Laureado → Descubrimiento
- `descubrió_elemento` - Laureado → Elemento
- `publicó` - Laureado → Artículo
- `trabaja_en_campo` - Laureado → Campo

**Estructura del Grafo**:
```json
{
  "nodes": {
    "nobel_marie_curie": {
      "type": "nobel_laureate",
      "properties": {
        "name": "Marie Curie",
        "field_of_work": "Física/Química",
        "wikidata_id": "Q7186"
      }
    },
    "discovery_radium": {
      "type": "discovery",
      "properties": {
        "label": "Radium",
        "discoverer": "Marie Curie",
        "date": "1898"
      }
    }
  },
  "edges": [
    {
      "source": "nobel_marie_curie",
      "target": "discovery_radium",
      "relation": "descubrió"
    }
  ]
}
```

---

### 3. **Vector Layer** - Capa Vectorial

**Archivo**: `vector_indexer.py`

**Responsabilidades**:
- Procesamiento de documentos (chunking semántico)
- Generación de embeddings
- Indexación en ChromaDB
- Persistencia de índice vectorial

**Pipeline de Procesamiento**:
```
Documento → Chunking → Embeddings → ChromaDB → Vector Index
```

**Chunking Estratégico**:
- **Datasets JSON**: Por entidad (1 chunk = 1 laureado/descubrimiento)
- **Markdown**: Por sección (división en headers `## `)
- **Chunk Size**: 512 tokens
- **Overlap**: 50 tokens

**Metadatos Enriquecidos**:
```python
DocumentChunk:
  - id: hash MD5 único
  - content: texto para embeddings
  - metadata: {type, name, wikidata_id, field, ...}
  - source: archivo origen
  - doc_type: nobel/discovery/medical/markdown
```

**Embeddings**:
- Modelo: `sentence-transformers/all-MiniLM-L6-v2`
- Dimensiones: 384
- Contexto: Multilingüe (inglés/español)

---

### 4. **Query Layer** - Capa de Consultas

**Archivo**: `query_engine.py`

**Responsabilidades**:
- Ejecución de consultas híbridas
- Búsqueda vectorial semántica
- Navegación de grafo estructural
- Fusión de resultados con re-ranking

**Modos de Consulta**:
1. **VECTOR_ONLY**: Solo búsqueda semántica (rápido, amplio)
2. **GRAPH_ONLY**: Solo navegación de grafo (estructural, preciso)
3. **HYBRID**: Combinación ponderada (recomendado)

**Algoritmo Híbrido**:
```python
def hybrid_search(query):
    # Fase 1: Recuperación paralela
    vector_results = vector_search(query, top_k=10)
    graph_results = graph_search(query, top_k=10)
    
    # Fase 2: Re-scoring con pesos
    for r in vector_results:
        r.score *= vector_weight  # default: 0.6
    
    for r in graph_results:
        r.score *= graph_weight   # default: 0.4
    
    # Fase 3: Fusión y ordenamiento
    combined = vector_results + graph_results
    combined.sort(key=lambda x: x.score, reverse=True)
    
    return combined[:top_k]
```

**Vector Retriever**:
- Basado en LlamaIndex `VectorIndexRetriever`
- ChromaDB persistent client
- Similarity search con cosine distance
- Top-K configurable (default: 5)

**Graph Retriever**:
- Búsqueda textual en propiedades de nodos
- Expansión con vecinos (1-hop)
- Construcción de contexto relacional

---

### 5. **Interface Layer** - Capa de Interfaz

**Archivos**: `.vscode-extension/src/extension.ts`, `query_cli.py`

**VS Code Extension**:
- Chat Participant: `@ciencia`
- 5 Slash Commands:
  - `/nobel_analysis` - Análisis de laureados
  - `/discovery_timeline` - Línea temporal
  - `/thermoml_lookup` - Propiedades termofísicas
  - `/graph_explore` - Exploración de grafo
  - `/medical_research` - Artículos médicos

**CLI**:
```bash
python query_cli.py --query "Marie Curie" --mode hybrid --top-k 5 --json
```

**Comunicación**:
- Extension (TypeScript) → Subprocess Python
- Query Engine → JSON Response
- Formateo Markdown en VS Code Chat

---

## 🔄 CI/CD Pipeline

**Archivo**: `.github/workflows/rag_update.yml`

**Triggers**:
- Push a `main` o `develop`
- Pull Request
- Cron semanal (Domingo 00:00 UTC)
- Manual dispatch

**Pipeline**:
```yaml
1. Checkout code
2. Setup Python 3.11
3. Install dependencies (requirements-rag.txt)
4. Build Knowledge Graph (graph_builder.py)
5. Build Vector Index (vector_indexer.py)
6. Validate Indexes
7. Generate Statistics
8. Commit updates (if changed)
9. Upload Artifact (30-day retention)
```

**Salidas**:
- `data/rag/indexes/knowledge_graph.json`
- `data/rag/indexes/chroma_db/`
- `data/rag/indexes/vector_index/`
- `data/rag/stats.json`

---

## 📈 Métricas y Estadísticas

**Archivo**: `data/rag/stats.json` (generado por CI/CD)

```json
{
  "graph": {
    "total_nodes": 2500,
    "total_edges": 5800,
    "node_types": {
      "nobel_laureate": 660,
      "discovery": 1000,
      "chemical_element": 118,
      "medical_article": 395,
      "nobel_prize": 327
    }
  },
  "vector": {
    "total_chunks": 3200,
    "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
    "chunk_size": 512,
    "vector_db": "chromadb"
  },
  "last_update": "2025-12-06T10:30:00Z"
}
```

---

## 🧪 Testing y Validación

### Unit Tests
```bash
pytest tests/test_rag_setup.py
pytest tests/test_graph_builder.py
pytest tests/test_vector_indexer.py
pytest tests/test_query_engine.py
```

### Integration Tests
```bash
python query_cli.py --query "Marie Curie" --mode hybrid
python graph_builder.py  # Validar construcción
python vector_indexer.py  # Validar indexación
```

### Validación de Índices
```python
from rag_setup import initialize_rag_system

config, loader = initialize_rag_system()

# Validar grafo
assert (config.index_dir / "knowledge_graph.json").exists()

# Validar vector index
assert (config.index_dir / "chroma_db").exists()
```

---

## 🚀 Deployment

### 1. Instalación de Dependencias
```bash
pip install -r requirements-rag.txt
```

### 2. Construcción de Índices
```bash
# Construir grafo
python graph_builder.py

# Construir índice vectorial
python vector_indexer.py
```

### 3. Instalación de Extensión
```bash
cd .vscode-extension
npm install
npm run compile
vsce package
code --install-extension grandes-hitos-ciencia-1.0.0.vsix
```

### 4. Configuración
En VS Code Settings (`Ctrl+,`):
```json
{
  "grandesHitos.ragMode": "hybrid",
  "grandesHitos.vectorWeight": 0.6,
  "grandesHitos.graphWeight": 0.4,
  "grandesHitos.topK": 5,
  "grandesHitos.pythonPath": "python"
}
```

---

## 🔧 Optimizaciones Futuras

### Fase 1: Performance
- [ ] Cache de embeddings (reduce re-computación)
- [ ] Batch processing para indexación
- [ ] Async queries en TypeScript
- [ ] Índice incremental (solo actualizar cambios)

### Fase 2: Features
- [ ] Multi-hop graph traversal (2-3 niveles)
- [ ] Filtros avanzados (fecha, campo, país)
- [ ] Exportación de resultados (PDF, JSON)
- [ ] Historial de consultas

### Fase 3: Inteligencia
- [ ] Re-ranking con modelo BERT
- [ ] Query expansion (sinónimos)
- [ ] Entity linking con Wikidata
- [ ] Generación de resúmenes (GPT integration)

---

## 📚 Referencias

### Frameworks
- **LlamaIndex**: https://docs.llamaindex.ai/
- **LangChain**: https://python.langchain.com/
- **ChromaDB**: https://docs.trychroma.com/
- **KuzuDB**: https://kuzudb.com/docs/

### Papers
- GraphRAG: https://arxiv.org/abs/2404.16130
- Sentence-BERT: https://arxiv.org/abs/1908.10084
- Knowledge Graphs: https://arxiv.org/abs/2003.02320

### VS Code API
- Chat Participant API: https://code.visualstudio.com/api/extension-guides/chat

---

**Versión**: 1.0  
**Última actualización**: 6 de diciembre de 2025  
**Autores**: Roberto Andres Flores Nuñez y Grandes Hitos de la Ciencia Team
