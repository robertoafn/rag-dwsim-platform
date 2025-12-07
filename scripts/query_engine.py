"""
Query Engine - Motor de Consultas Híbrido (Vector + Graph)
Grandes Hitos de la Ciencia - Sistema RAG

Motor de consultas que combina:
- Búsqueda vectorial (semántica) con ChromaDB
- Navegación de grafo (estructural) con KuzuDB
- Fusión de resultados con re-ranking

Autor: Sistema RAG - Grandes Hitos de la Ciencia
Versión: 1.0
Fecha: Diciembre 6, 2025
"""

import logging
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

try:
    from llama_index.core import VectorStoreIndex, load_index_from_storage, StorageContext
    from llama_index.core.retrievers import VectorIndexRetriever
    from llama_index.vector_stores.chroma import ChromaVectorStore
    from llama_index.embeddings.huggingface import HuggingFaceEmbedding
    import chromadb
    LLAMAINDEX_AVAILABLE = True
except ImportError:
    LLAMAINDEX_AVAILABLE = False
    logging.warning("LlamaIndex no disponible")

import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class QueryMode(Enum):
    """Modos de consulta disponibles"""
    VECTOR_ONLY = "vector"  # Solo búsqueda semántica
    GRAPH_ONLY = "graph"    # Solo navegación de grafo
    HYBRID = "hybrid"        # Combinación (default)


@dataclass
class QueryResult:
    """Resultado de una consulta"""
    content: str
    score: float
    source: str
    metadata: Dict[str, Any]
    retrieval_mode: str


@dataclass
class HybridResult:
    """Resultado combinado de búsqueda híbrida"""
    query: str
    vector_results: List[QueryResult]
    graph_results: List[QueryResult]
    combined_results: List[QueryResult]
    total_results: int


class VectorRetriever:
    """Recuperador basado en búsqueda vectorial semántica"""
    
    def __init__(self, config):
        self.config = config
        self.index = None
        self.retriever = None
        
        if not LLAMAINDEX_AVAILABLE:
            raise ImportError("LlamaIndex requerido")
        
        self._load_index()
    
    def _load_index(self):
        """Cargar índice vectorial existente"""
        logger.info("📚 Cargando índice vectorial...")
        
        try:
            # Configurar ChromaDB
            chroma_client = chromadb.PersistentClient(
                path=str(self.config.index_dir / "chroma_db")
            )
            
            chroma_collection = chroma_client.get_collection(
                name=self.config.vector_collection_name
            )
            
            vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
            
            # Cargar índice
            storage_context = StorageContext.from_defaults(
                vector_store=vector_store,
                persist_dir=str(self.config.index_dir / "vector_index")
            )
            
            self.index = load_index_from_storage(storage_context)
            
            # Configurar retriever
            self.retriever = VectorIndexRetriever(
                index=self.index,
                similarity_top_k=10
            )
            
            logger.info("  ✓ Índice vectorial cargado")
            
        except Exception as e:
            logger.error(f"Error cargando índice: {e}")
            raise
    
    def search(self, query: str, top_k: int = 5) -> List[QueryResult]:
        """Búsqueda semántica vectorial"""
        logger.info(f"🔍 Búsqueda vectorial: '{query}' (top_k={top_k})")
        
        try:
            # Recuperar nodos relevantes
            nodes = self.retriever.retrieve(query)
            
            results = []
            for node in nodes[:top_k]:
                result = QueryResult(
                    content=node.text,
                    score=node.score,
                    source=node.metadata.get('filename', 'Unknown'),
                    metadata=node.metadata,
                    retrieval_mode='vector'
                )
                results.append(result)
            
            logger.info(f"  ✓ {len(results)} resultados vectoriales")
            return results
            
        except Exception as e:
            logger.error(f"Error en búsqueda vectorial: {e}")
            return []


class GraphRetriever:
    """Recuperador basado en navegación de grafo de conocimiento"""
    
    def __init__(self, config):
        self.config = config
        self.graph = None
        self._load_graph()
    
    def _load_graph(self):
        """Cargar grafo de conocimiento"""
        logger.info("🕸️  Cargando grafo de conocimiento...")
        
        graph_file = self.config.index_dir / "knowledge_graph.json"
        
        if not graph_file.exists():
            logger.warning(f"Grafo no encontrado en {graph_file}")
            self.graph = {'nodes': {}, 'edges': []}
            return
        
        try:
            with open(graph_file, 'r', encoding='utf-8') as f:
                self.graph = json.load(f)
            
            logger.info(f"  ✓ Grafo cargado: {len(self.graph['nodes'])} nodos, {len(self.graph['edges'])} aristas")
            
        except Exception as e:
            logger.error(f"Error cargando grafo: {e}")
            self.graph = {'nodes': {}, 'edges': []}
    
    def search(self, query: str, top_k: int = 5) -> List[QueryResult]:
        """Búsqueda estructural en grafo"""
        logger.info(f"🕸️  Búsqueda en grafo: '{query}' (top_k={top_k})")
        
        # Buscar nodos por coincidencia de texto
        matching_nodes = self._find_matching_nodes(query)
        
        # Expandir con vecinos
        results = []
        for node_id, node_data in matching_nodes[:top_k]:
            # Obtener contexto del nodo
            context = self._build_node_context(node_id, node_data)
            
            result = QueryResult(
                content=context,
                score=node_data.get('_relevance_score', 0.5),
                source='knowledge_graph',
                metadata={
                    'node_id': node_id,
                    'node_type': node_data.get('type'),
                    **node_data.get('properties', {})
                },
                retrieval_mode='graph'
            )
            results.append(result)
        
        logger.info(f"  ✓ {len(results)} resultados de grafo")
        return results
    
    def _find_matching_nodes(self, query: str) -> List[Tuple[str, Dict]]:
        """Encontrar nodos que coincidan con la consulta"""
        query_lower = query.lower()
        matches = []
        
        for node_id, node_data in self.graph['nodes'].items():
            props = node_data.get('properties', {})
            
            # Buscar en propiedades del nodo
            searchable_text = ' '.join([
                str(v).lower() for v in props.values() if v
            ])
            
            if query_lower in searchable_text:
                # Score simple basado en coincidencias
                relevance = searchable_text.count(query_lower) * 0.1
                node_data['_relevance_score'] = min(relevance, 1.0)
                matches.append((node_id, node_data))
        
        # Ordenar por relevancia
        matches.sort(key=lambda x: x[1]['_relevance_score'], reverse=True)
        return matches
    
    def _build_node_context(self, node_id: str, node_data: Dict) -> str:
        """Construir contexto textual del nodo incluyendo vecinos"""
        node_type = node_data.get('type')
        props = node_data.get('properties', {})
        
        # Texto base del nodo
        context_parts = [f"Tipo: {node_type}"]
        
        if node_type == 'nobel_laureate':
            context_parts.append(f"Nombre: {props.get('name')}")
            context_parts.append(f"Campo: {props.get('field_of_work')}")
        elif node_type == 'discovery':
            context_parts.append(f"Descubrimiento: {props.get('label')}")
            context_parts.append(f"Descubridor: {props.get('discoverer')}")
            context_parts.append(f"Fecha: {props.get('date')}")
        
        # Agregar relaciones
        related = self._get_related_nodes(node_id)
        if related:
            context_parts.append(f"\nRelaciones: {', '.join(related[:3])}")
        
        return '\n'.join(context_parts)
    
    def _get_related_nodes(self, node_id: str) -> List[str]:
        """Obtener nodos relacionados"""
        related = []
        
        for edge in self.graph['edges']:
            if edge['source'] == node_id:
                target_node = self.graph['nodes'].get(edge['target'])
                if target_node:
                    relation = edge.get('relation', 'relacionado')
                    name = target_node.get('properties', {}).get('name', 'Unknown')
                    related.append(f"{relation} con {name}")
            elif edge['target'] == node_id:
                source_node = self.graph['nodes'].get(edge['source'])
                if source_node:
                    name = source_node.get('properties', {}).get('name', 'Unknown')
                    related.append(f"referenciado por {name}")
        
        return related


class HybridQueryEngine:
    """Motor de consultas híbrido que combina Vector + Graph"""
    
    def __init__(self, config):
        self.config = config
        self.vector_retriever = VectorRetriever(config)
        self.graph_retriever = GraphRetriever(config)
        
        logger.info("✅ Query Engine inicializado")
    
    def query(
        self,
        query_text: str,
        mode: QueryMode = QueryMode.HYBRID,
        top_k: int = 5,
        vector_weight: float = 0.6,
        graph_weight: float = 0.4
    ) -> HybridResult:
        """
        Ejecutar consulta híbrida
        
        Args:
            query_text: Texto de consulta
            mode: Modo de consulta (vector/graph/hybrid)
            top_k: Número de resultados a devolver
            vector_weight: Peso para resultados vectoriales (0-1)
            graph_weight: Peso para resultados de grafo (0-1)
        
        Returns:
            HybridResult con resultados combinados
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"🔎 CONSULTA: {query_text}")
        logger.info(f"   Modo: {mode.value} | Top-K: {top_k}")
        logger.info(f"{'='*60}")
        
        vector_results = []
        graph_results = []
        
        # Búsqueda vectorial
        if mode in [QueryMode.VECTOR_ONLY, QueryMode.HYBRID]:
            vector_results = self.vector_retriever.search(query_text, top_k=top_k)
        
        # Búsqueda en grafo
        if mode in [QueryMode.GRAPH_ONLY, QueryMode.HYBRID]:
            graph_results = self.graph_retriever.search(query_text, top_k=top_k)
        
        # Combinar resultados
        combined = self._merge_results(
            vector_results,
            graph_results,
            vector_weight,
            graph_weight,
            top_k
        )
        
        result = HybridResult(
            query=query_text,
            vector_results=vector_results,
            graph_results=graph_results,
            combined_results=combined,
            total_results=len(combined)
        )
        
        logger.info(f"\n📊 RESULTADOS:")
        logger.info(f"   Vector: {len(vector_results)}")
        logger.info(f"   Grafo: {len(graph_results)}")
        logger.info(f"   Combinados: {len(combined)}")
        logger.info(f"{'='*60}\n")
        
        return result
    
    def _merge_results(
        self,
        vector_results: List[QueryResult],
        graph_results: List[QueryResult],
        vector_weight: float,
        graph_weight: float,
        top_k: int
    ) -> List[QueryResult]:
        """Fusionar y re-rankear resultados"""
        
        # Re-score con pesos
        for result in vector_results:
            result.score *= vector_weight
        
        for result in graph_results:
            result.score *= graph_weight
        
        # Combinar y deduplicar
        all_results = vector_results + graph_results
        
        # Ordenar por score
        all_results.sort(key=lambda x: x.score, reverse=True)
        
        # Retornar top-k
        return all_results[:top_k]
    
    def format_results(self, result: HybridResult) -> str:
        """Formatear resultados para visualización"""
        output = []
        output.append(f"\n🔍 Consulta: {result.query}")
        output.append(f"📊 Total resultados: {result.total_results}\n")
        
        for i, res in enumerate(result.combined_results, 1):
            output.append(f"\n--- Resultado {i} (Score: {res.score:.3f}) ---")
            output.append(f"Fuente: {res.source}")
            output.append(f"Modo: {res.retrieval_mode}")
            output.append(f"\nContenido:\n{res.content[:300]}...")
            output.append(f"\nMetadata: {json.dumps(res.metadata, indent=2, ensure_ascii=False)}")
        
        return '\n'.join(output)


def demo_queries():
    """Demostración con consultas de ejemplo"""
    from rag_setup import initialize_rag_system
    
    print("\n" + "="*60)
    print("🚀 DEMO: Hybrid Query Engine")
    print("="*60)
    
    # Inicializar
    config, _ = initialize_rag_system()
    engine = HybridQueryEngine(config)
    
    # Consultas de prueba
    queries = [
        "Marie Curie descubrimientos",
        "vacunas contra enfermedades infecciosas",
        "elementos químicos descubiertos en el siglo XX",
        "premios Nobel de física relatividad"
    ]
    
    for query in queries:
        result = engine.query(
            query_text=query,
            mode=QueryMode.HYBRID,
            top_k=3
        )
        
        print(engine.format_results(result))
        print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    demo_queries()
