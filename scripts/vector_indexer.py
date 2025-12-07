"""
Vector Indexer - Indexador Vectorial para RAG
Grandes Hitos de la Ciencia - Sistema de Embeddings

Este módulo crea y mantiene el índice vectorial para búsqueda semántica:
- Procesa documentación y datasets
- Genera embeddings con modelos de lenguaje
- Indexa en Vector Database (ChromaDB)
- Permite búsqueda semántica eficiente

Autor: Sistema RAG - Grandes Hitos de la Ciencia
Versión: 1.0
Fecha: Diciembre 6, 2025
"""

import os
import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import hashlib

# RAG imports
try:
    from llama_index.core import (
        Document,
        VectorStoreIndex,
        ServiceContext,
        StorageContext,
        Settings
    )
    from llama_index.core.node_parser import SimpleNodeParser
    from llama_index.embeddings.huggingface import HuggingFaceEmbedding
    from llama_index.vector_stores.chroma import ChromaVectorStore
    import chromadb
    LLAMAINDEX_AVAILABLE = True
except ImportError:
    LLAMAINDEX_AVAILABLE = False
    logging.warning("LlamaIndex no disponible. Instalar con: pip install -r requirements-rag.txt")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class DocumentChunk:
    """Representa un fragmento de documento indexable"""
    id: str
    content: str
    metadata: Dict[str, Any]
    source: str
    doc_type: str


class DocumentProcessor:
    """Procesador de documentos para chunking semántico"""
    
    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.chunks: List[DocumentChunk] = []
    
    def process_json_dataset(self, filepath: Path, dataset_type: str) -> List[DocumentChunk]:
        """Procesar dataset JSON y crear chunks"""
        logger.info(f"  → Procesando {dataset_type}: {filepath.name}")
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            chunks = []
            
            if dataset_type == 'nobel':
                chunks = self._process_nobel_data(data)
            elif dataset_type == 'discoveries':
                chunks = self._process_discoveries_data(data)
            elif dataset_type == 'medical':
                chunks = self._process_medical_data(data)
            elif dataset_type == 'elements':
                chunks = self._process_elements_data(data)
            
            logger.info(f"    ✓ {len(chunks)} chunks creados")
            return chunks
            
        except Exception as e:
            logger.error(f"Error procesando {filepath}: {e}")
            return []
    
    def _process_nobel_data(self, data: Dict) -> List[DocumentChunk]:
        """Procesar datos de Nobel"""
        chunks = []
        laureates = data.get('laureates', [])
        
        for laureate in laureates:
            # Crear texto rico para embeddings
            name = laureate.get('name', 'Unknown')
            field = laureate.get('field_of_work', 'Unknown')
            prizes_text = ', '.join([
                f"{p.get('prize', '')} ({p.get('year', '')}): {p.get('motivation', '')}"
                for p in laureate.get('prizes', [])
            ])
            
            content = f"""
            Laureado Nobel: {name}
            Campo: {field}
            Género: {laureate.get('gender', 'Unknown')}
            Nacimiento: {laureate.get('birth_place', 'Unknown')} ({laureate.get('birth_date', 'Unknown')})
            Ciudadanía: {laureate.get('citizenship', 'Unknown')}
            
            Premios: {prizes_text}
            """.strip()
            
            chunk_id = self._generate_id(f"nobel_{name}")
            
            chunk = DocumentChunk(
                id=chunk_id,
                content=content,
                metadata={
                    'type': 'nobel_laureate',
                    'name': name,
                    'wikidata_id': laureate.get('wikidata_id'),
                    'field': field,
                    'birth_year': laureate.get('demographics', {}).get('birth_year')
                },
                source='nobel_laureates_complete.json',
                doc_type='nobel'
            )
            
            chunks.append(chunk)
        
        return chunks
    
    def _process_discoveries_data(self, data: Dict) -> List[DocumentChunk]:
        """Procesar datos de descubrimientos"""
        chunks = []
        
        for category in ['scientific_discoveries', 'inventions', 'mathematical_discoveries', 'astronomical_discoveries']:
            discoveries = data.get(category, [])
            
            for disc in discoveries:
                label = disc.get('label', 'Unknown')
                discoverer = disc.get('discoverer', 'Unknown')
                date = disc.get('date', 'Unknown')
                field = disc.get('field', 'Unknown')
                
                content = f"""
                Descubrimiento: {label}
                Categoría: {category.replace('_', ' ').title()}
                Descubridor: {discoverer}
                Fecha: {date}
                Campo: {field}
                Ubicación: {disc.get('location', 'Unknown')}
                """.strip()
                
                chunk_id = self._generate_id(f"discovery_{label}_{date}")
                
                chunk = DocumentChunk(
                    id=chunk_id,
                    content=content,
                    metadata={
                        'type': 'discovery',
                        'label': label,
                        'category': category,
                        'discoverer': discoverer,
                        'date': date,
                        'wikidata_id': disc.get('wikidata_id')
                    },
                    source='discoveries_complete.json',
                    doc_type='discovery'
                )
                
                chunks.append(chunk)
        
        return chunks
    
    def _process_medical_data(self, data: Dict) -> List[DocumentChunk]:
        """Procesar datos médicos"""
        chunks = []
        
        for category, articles in data.get('data', {}).items():
            for article in articles[:100]:  # Limitar para eficiencia
                title = article.get('title', 'Unknown')
                abstract = article.get('abstract', '')
                authors = ', '.join(article.get('authors', [])[:5])
                
                content = f"""
                Artículo Médico: {title}
                Categoría: {category.replace('_', ' ').title()}
                Autores: {authors}
                Revista: {article.get('journal', 'Unknown')}
                Fecha: {article.get('publication_date', 'Unknown')}
                
                Resumen: {abstract[:500]}...
                """.strip()
                
                chunk_id = self._generate_id(f"medical_{article.get('pmid', title)}")
                
                chunk = DocumentChunk(
                    id=chunk_id,
                    content=content,
                    metadata={
                        'type': 'medical_article',
                        'title': title,
                        'category': category,
                        'pmid': article.get('pmid'),
                        'doi': article.get('doi'),
                        'publication_date': article.get('publication_date')
                    },
                    source='medical_discoveries_complete.json',
                    doc_type='medical'
                )
                
                chunks.append(chunk)
        
        return chunks
    
    def _process_elements_data(self, data: Any) -> List[DocumentChunk]:
        """Procesar datos de elementos químicos"""
        chunks = []
        
        if isinstance(data, list):
            for element in data:
                name = element.get('name', 'Unknown')
                symbol = element.get('symbol', '')
                
                content = f"""
                Elemento Químico: {name} ({symbol})
                Número Atómico: {element.get('atomic_number', 'Unknown')}
                Descubridor: {element.get('discoverer', 'Unknown')}
                Año de Descubrimiento: {element.get('discovery_year', 'Unknown')}
                Ubicación: {element.get('discovery_location', 'Unknown')}
                """.strip()
                
                chunk_id = self._generate_id(f"element_{symbol}")
                
                chunk = DocumentChunk(
                    id=chunk_id,
                    content=content,
                    metadata={
                        'type': 'chemical_element',
                        'name': name,
                        'symbol': symbol,
                        'atomic_number': element.get('atomic_number')
                    },
                    source='nobel_elements.json',
                    doc_type='element'
                )
                
                chunks.append(chunk)
        
        return chunks
    
    def process_markdown_file(self, filepath: Path) -> List[DocumentChunk]:
        """Procesar archivo Markdown"""
        logger.info(f"  → Procesando Markdown: {filepath.name}")
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Dividir por secciones (headers)
            sections = content.split('\n## ')
            chunks = []
            
            for i, section in enumerate(sections):
                if not section.strip():
                    continue
                
                # Limitar tamaño de chunk
                section_content = section[:self.chunk_size]
                
                chunk_id = self._generate_id(f"{filepath.stem}_section_{i}")
                
                chunk = DocumentChunk(
                    id=chunk_id,
                    content=section_content,
                    metadata={
                        'type': 'documentation',
                        'filename': filepath.name,
                        'section': i
                    },
                    source=str(filepath),
                    doc_type='markdown'
                )
                
                chunks.append(chunk)
            
            logger.info(f"    ✓ {len(chunks)} chunks creados")
            return chunks
            
        except Exception as e:
            logger.error(f"Error procesando {filepath}: {e}")
            return []
    
    def _generate_id(self, text: str) -> str:
        """Generar ID único para chunk"""
        return hashlib.md5(text.encode()).hexdigest()


class VectorIndexBuilder:
    """Constructor del índice vectorial con LlamaIndex"""
    
    def __init__(self, config):
        self.config = config
        self.processor = DocumentProcessor(
            chunk_size=config.chunk_size,
            chunk_overlap=config.chunk_overlap
        )
        self.all_chunks: List[DocumentChunk] = []
        
        if not LLAMAINDEX_AVAILABLE:
            raise ImportError("LlamaIndex no está instalado. Ejecutar: pip install -r requirements-rag.txt")
    
    def build_index(self):
        """Construir índice vectorial completo"""
        logger.info("🔨 Construyendo índice vectorial...")
        
        # Fase 1: Procesar todos los documentos
        self._process_all_documents()
        
        # Fase 2: Crear índice con LlamaIndex
        self._create_vector_index()
        
        logger.info("✅ Índice vectorial construido exitosamente")
    
    def _process_all_documents(self):
        """Procesar todos los documentos disponibles"""
        logger.info("📄 Procesando documentos...")
        
        # Procesar JSON datasets
        datasets = [
            (self.config.nobel_file, 'nobel'),
            (self.config.discoveries_file, 'discoveries'),
            (self.config.medical_file, 'medical'),
            (self.config.elements_file, 'elements')
        ]
        
        for filepath, dtype in datasets:
            if filepath.exists():
                chunks = self.processor.process_json_dataset(filepath, dtype)
                self.all_chunks.extend(chunks)
        
        # Procesar Markdown
        for doc_file in self.config.docs_files:
            if doc_file.exists():
                chunks = self.processor.process_markdown_file(doc_file)
                self.all_chunks.extend(chunks)
        
        logger.info(f"  ✓ Total chunks procesados: {len(self.all_chunks)}")
    
    def _create_vector_index(self):
        """Crear índice vectorial con ChromaDB"""
        logger.info("🔮 Creando índice vectorial...")
        
        # Configurar embeddings
        embed_model = HuggingFaceEmbedding(
            model_name=self.config.embedding_model
        )
        
        Settings.embed_model = embed_model
        Settings.chunk_size = self.config.chunk_size
        Settings.chunk_overlap = self.config.chunk_overlap
        
        # Crear documentos de LlamaIndex
        documents = []
        for chunk in self.all_chunks:
            doc = Document(
                text=chunk.content,
                metadata=chunk.metadata,
                id_=chunk.id
            )
            documents.append(doc)
        
        # Inicializar ChromaDB
        chroma_client = chromadb.PersistentClient(
            path=str(self.config.index_dir / "chroma_db")
        )
        
        chroma_collection = chroma_client.get_or_create_collection(
            name=self.config.vector_collection_name
        )
        
        vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
        storage_context = StorageContext.from_defaults(vector_store=vector_store)
        
        # Crear índice
        logger.info(f"  → Indexando {len(documents)} documentos...")
        index = VectorStoreIndex.from_documents(
            documents,
            storage_context=storage_context,
            show_progress=True
        )
        
        # Guardar índice
        index.storage_context.persist(
            persist_dir=str(self.config.index_dir / "vector_index")
        )
        
        logger.info(f"  ✓ Índice guardado en: {self.config.index_dir}")


if __name__ == "__main__":
    from rag_setup import initialize_rag_system
    
    # Inicializar sistema
    config, loader = initialize_rag_system()
    
    # Construir índice vectorial
    print("\n" + "="*60)
    builder = VectorIndexBuilder(config)
    builder.build_index()
    
    print(f"\n📊 Resumen:")
    print(f"  Total chunks: {len(builder.all_chunks)}")
    print(f"  Modelo embeddings: {config.embedding_model}")
    print(f"  Vector DB: {config.vector_db_type}")
    print("="*60)
