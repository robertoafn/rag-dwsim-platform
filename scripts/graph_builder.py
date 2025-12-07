"""
Graph Builder - Constructor del Knowledge Graph
Grandes Hitos de la Ciencia - Sistema GraphRAG

Este módulo construye el grafo de conocimiento que modela:
- Nodos: Laureados Nobel, Descubrimientos, Elementos, Compuestos, Publicaciones
- Relaciones: ganó_premio, descubrió, tiene_propiedad, publicó, colaboró_con

Autor: Sistema RAG - Grandes Hitos de la Ciencia
Versión: 1.0
Fecha: Diciembre 6, 2025
"""

import os
import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from collections import defaultdict
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Node:
    """Representa un nodo en el grafo de conocimiento"""
    id: str
    type: str  # nobel, discovery, element, compound, publication, property
    properties: Dict[str, Any] = field(default_factory=dict)
    
    def __hash__(self):
        return hash(self.id)
    
    def __eq__(self, other):
        return isinstance(other, Node) and self.id == other.id


@dataclass
class Edge:
    """Representa una relación entre nodos"""
    source: str
    target: str
    relation: str  # ganó_premio, descubrió, tiene_propiedad, etc.
    properties: Dict[str, Any] = field(default_factory=dict)
    
    def __hash__(self):
        return hash((self.source, self.relation, self.target))


class KnowledgeGraph:
    """Grafo de conocimiento para el proyecto"""
    
    def __init__(self):
        self.nodes: Dict[str, Node] = {}
        self.edges: List[Edge] = []
        self.node_types: Dict[str, int] = defaultdict(int)
        self.relation_types: Dict[str, int] = defaultdict(int)
    
    def add_node(self, node: Node):
        """Agregar nodo al grafo"""
        if node.id not in self.nodes:
            self.nodes[node.id] = node
            self.node_types[node.type] += 1
            logger.debug(f"Nodo agregado: {node.id} ({node.type})")
    
    def add_edge(self, edge: Edge):
        """Agregar relación al grafo"""
        # Verificar que los nodos existan
        if edge.source in self.nodes and edge.target in self.nodes:
            self.edges.append(edge)
            self.relation_types[edge.relation] += 1
            logger.debug(f"Relación agregada: {edge.source} --[{edge.relation}]--> {edge.target}")
        else:
            logger.warning(f"Relación ignorada (nodos no existen): {edge.source} -> {edge.target}")
    
    def get_node(self, node_id: str) -> Optional[Node]:
        """Obtener nodo por ID"""
        return self.nodes.get(node_id)
    
    def get_neighbors(self, node_id: str, relation: Optional[str] = None) -> List[Node]:
        """Obtener vecinos de un nodo"""
        neighbors = []
        for edge in self.edges:
            if edge.source == node_id:
                if relation is None or edge.relation == relation:
                    neighbor = self.nodes.get(edge.target)
                    if neighbor:
                        neighbors.append(neighbor)
        return neighbors
    
    def stats(self) -> Dict[str, Any]:
        """Estadísticas del grafo"""
        return {
            'total_nodes': len(self.nodes),
            'total_edges': len(self.edges),
            'node_types': dict(self.node_types),
            'relation_types': dict(self.relation_types)
        }


class GraphBuilder:
    """Constructor del grafo de conocimiento desde datasets"""
    
    def __init__(self, datasets: Dict[str, Any]):
        self.datasets = datasets
        self.graph = KnowledgeGraph()
        self.entity_mapping = {}  # Mapeo para resolver referencias
    
    def build_complete_graph(self) -> KnowledgeGraph:
        """Construir grafo completo desde todos los datasets"""
        logger.info("🔨 Construyendo Knowledge Graph...")
        
        # Fase 1: Crear nodos
        self._build_nobel_nodes()
        self._build_discovery_nodes()
        self._build_element_nodes()
        self._build_medical_nodes()
        
        # Fase 2: Crear relaciones
        self._build_nobel_relations()
        self._build_discovery_relations()
        self._build_element_relations()
        
        # Estadísticas
        stats = self.graph.stats()
        logger.info("✅ Knowledge Graph construido:")
        logger.info(f"  📊 Nodos: {stats['total_nodes']}")
        logger.info(f"  🔗 Relaciones: {stats['total_edges']}")
        logger.info(f"  📁 Tipos de nodos: {stats['node_types']}")
        logger.info(f"  🔀 Tipos de relaciones: {stats['relation_types']}")
        
        return self.graph
    
    def _build_nobel_nodes(self):
        """Crear nodos de laureados Nobel"""
        if 'nobel' not in self.datasets:
            return
        
        logger.info("  → Procesando laureados Nobel...")
        nobel_data = self.datasets['nobel']
        laureates = nobel_data.get('laureates', [])
        
        for laureate in laureates:
            node_id = f"nobel_{laureate.get('wikidata_id', laureate.get('name', '').replace(' ', '_'))}"
            
            node = Node(
                id=node_id,
                type='nobel_laureate',
                properties={
                    'name': laureate.get('name'),
                    'wikidata_id': laureate.get('wikidata_id'),
                    'gender': laureate.get('gender'),
                    'birth_date': laureate.get('birth_date'),
                    'birth_place': laureate.get('birth_place'),
                    'birth_coords': laureate.get('birth_coords'),
                    'citizenship': laureate.get('citizenship'),
                    'field_of_work': laureate.get('field_of_work'),
                    'demographics': laureate.get('demographics', {})
                }
            )
            
            self.graph.add_node(node)
            
            # Mapear para referencias posteriores
            self.entity_mapping[laureate.get('name', '').lower()] = node_id
        
        logger.info(f"    ✓ {self.graph.node_types['nobel_laureate']} laureados Nobel")
    
    def _build_discovery_nodes(self):
        """Crear nodos de descubrimientos"""
        if 'discoveries' not in self.datasets:
            return
        
        logger.info("  → Procesando descubrimientos...")
        disc_data = self.datasets['discoveries']
        
        # Procesar descubrimientos científicos
        for category in ['scientific_discoveries', 'inventions', 'mathematical_discoveries', 'astronomical_discoveries']:
            discoveries = disc_data.get(category, [])
            
            for disc in discoveries:
                node_id = f"discovery_{disc.get('wikidata_id', disc.get('label', '').replace(' ', '_'))}"
                
                node = Node(
                    id=node_id,
                    type='discovery',
                    properties={
                        'label': disc.get('label'),
                        'wikidata_id': disc.get('wikidata_id'),
                        'discoverer': disc.get('discoverer'),
                        'date': disc.get('date'),
                        'field': disc.get('field'),
                        'location': disc.get('location'),
                        'category': category
                    }
                )
                
                self.graph.add_node(node)
        
        logger.info(f"    ✓ {self.graph.node_types['discovery']} descubrimientos")
    
    def _build_element_nodes(self):
        """Crear nodos de elementos químicos"""
        if 'elements' not in self.datasets:
            return
        
        logger.info("  → Procesando elementos químicos...")
        elements = self.datasets['elements']
        
        if isinstance(elements, list):
            for element in elements:
                node_id = f"element_{element.get('symbol', element.get('name', '').replace(' ', '_'))}"
                
                node = Node(
                    id=node_id,
                    type='chemical_element',
                    properties={
                        'name': element.get('name'),
                        'symbol': element.get('symbol'),
                        'atomic_number': element.get('atomic_number'),
                        'discoverer': element.get('discoverer'),
                        'discovery_year': element.get('discovery_year'),
                        'discovery_location': element.get('discovery_location')
                    }
                )
                
                self.graph.add_node(node)
        
        logger.info(f"    ✓ {self.graph.node_types['chemical_element']} elementos químicos")
    
    def _build_medical_nodes(self):
        """Crear nodos de descubrimientos médicos"""
        if 'medical' not in self.datasets:
            return
        
        logger.info("  → Procesando descubrimientos médicos...")
        medical_data = self.datasets['medical']
        
        for category, articles in medical_data.get('data', {}).items():
            for article in articles[:50]:  # Limitar para eficiencia
                node_id = f"medical_{article.get('pmid', article.get('title', '').replace(' ', '_')[:50])}"
                
                node = Node(
                    id=node_id,
                    type='medical_article',
                    properties={
                        'title': article.get('title'),
                        'pmid': article.get('pmid'),
                        'doi': article.get('doi'),
                        'authors': article.get('authors', []),
                        'publication_date': article.get('publication_date'),
                        'journal': article.get('journal'),
                        'category': category
                    }
                )
                
                self.graph.add_node(node)
        
        logger.info(f"    ✓ {self.graph.node_types['medical_article']} artículos médicos")
    
    def _build_nobel_relations(self):
        """Crear relaciones de premios Nobel"""
        if 'nobel' not in self.datasets:
            return
        
        logger.info("  → Creando relaciones Nobel...")
        nobel_data = self.datasets['nobel']
        laureates = nobel_data.get('laureates', [])
        
        for laureate in laureates:
            laureate_id = f"nobel_{laureate.get('wikidata_id', laureate.get('name', '').replace(' ', '_'))}"
            
            # Relaciones con premios
            for prize in laureate.get('prizes', []):
                # Crear nodo de premio si no existe
                prize_year = prize.get('year', 'unknown')
                prize_type = prize.get('prize', 'Unknown')
                prize_id = f"prize_{prize_type.replace(' ', '_')}_{prize_year}"
                
                prize_node = Node(
                    id=prize_id,
                    type='nobel_prize',
                    properties={
                        'prize_type': prize_type,
                        'year': prize_year,
                        'motivation': prize.get('motivation')
                    }
                )
                
                self.graph.add_node(prize_node)
                
                # Relación: laureado ganó premio
                edge = Edge(
                    source=laureate_id,
                    target=prize_id,
                    relation='ganó_premio',
                    properties={'year': prize_year}
                )
                
                self.graph.add_edge(edge)
        
        logger.info(f"    ✓ {self.graph.relation_types['ganó_premio']} relaciones de premios")
    
    def _build_discovery_relations(self):
        """Crear relaciones de descubrimientos"""
        logger.info("  → Creando relaciones de descubrimientos...")
        
        # Conectar descubrimientos con descubridores Nobel
        for disc_id, disc_node in self.graph.nodes.items():
            if disc_node.type == 'discovery':
                discoverer_name = disc_node.properties.get('discoverer', '').lower()
                
                # Buscar si el descubridor es un laureado Nobel
                laureate_id = self.entity_mapping.get(discoverer_name)
                
                if laureate_id:
                    edge = Edge(
                        source=laureate_id,
                        target=disc_id,
                        relation='descubrió',
                        properties={'date': disc_node.properties.get('date')}
                    )
                    
                    self.graph.add_edge(edge)
        
        logger.info(f"    ✓ {self.graph.relation_types.get('descubrió', 0)} relaciones descubrió")
    
    def _build_element_relations(self):
        """Crear relaciones de elementos químicos"""
        logger.info("  → Creando relaciones de elementos...")
        
        # Conectar elementos con descubridores
        for elem_id, elem_node in self.graph.nodes.items():
            if elem_node.type == 'chemical_element':
                discoverer = elem_node.properties.get('discoverer', '')
                discoverer_name = discoverer.lower() if discoverer else ''
                
                laureate_id = self.entity_mapping.get(discoverer_name)
                
                if laureate_id:
                    edge = Edge(
                        source=laureate_id,
                        target=elem_id,
                        relation='descubrió_elemento',
                        properties={'year': elem_node.properties.get('discovery_year')}
                    )
                    
                    self.graph.add_edge(edge)
        
        logger.info(f"    ✓ {self.graph.relation_types.get('descubrió_elemento', 0)} relaciones de elementos")
    
    def export_to_dict(self) -> Dict[str, Any]:
        """Exportar grafo a diccionario para serialización"""
        return {
            'nodes': [
                {
                    'id': node.id,
                    'type': node.type,
                    'properties': node.properties
                }
                for node in self.graph.nodes.values()
            ],
            'edges': [
                {
                    'source': edge.source,
                    'target': edge.target,
                    'relation': edge.relation,
                    'properties': edge.properties
                }
                for edge in self.graph.edges
            ],
            'stats': self.graph.stats()
        }
    
    def save_graph(self, filepath: Path):
        """Guardar grafo en archivo JSON"""
        graph_data = self.export_to_dict()
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(graph_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"💾 Grafo guardado en: {filepath}")


if __name__ == "__main__":
    from rag_setup import initialize_rag_system
    
    # Inicializar sistema
    config, loader = initialize_rag_system()
    
    # Cargar datasets
    datasets = loader.load_all()
    
    # Construir grafo
    print("\n" + "="*60)
    builder = GraphBuilder(datasets)
    graph = builder.build_complete_graph()
    
    # Guardar grafo
    output_file = config.index_dir / "knowledge_graph.json"
    builder.save_graph(output_file)
    
    print("\n📊 Estadísticas finales:")
    stats = graph.stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")
