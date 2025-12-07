"""
RAG Setup - Configuración del Sistema RAG Híbrido
Grandes Hitos de la Ciencia - Sistema de Retrieval-Augmented Generation

Este módulo configura la infraestructura RAG combinando:
- Vector RAG (LlamaIndex) para búsqueda semántica rápida
- GraphRAG para análisis estructural de relaciones

Autor: Sistema RAG - Grandes Hitos de la Ciencia
Versión: 1.0
Fecha: Diciembre 6, 2025
"""

import os
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RAGConfig:
    """Configuración centralizada del sistema RAG"""
    
    def __init__(self, base_dir: Optional[str] = None):
        self.base_dir = Path(base_dir) if base_dir else Path.cwd()
        
        # Directorios del proyecto
        self.data_dir = self.base_dir / "data"
        self.index_dir = self.base_dir / "rag_indexes"
        self.cache_dir = self.base_dir / ".rag_cache"
        
        # Archivos de datos principales
        self.nobel_file = self.base_dir / "nobel_laureates_complete.json"
        self.discoveries_file = self.base_dir / "discoveries_complete.json"
        self.medical_file = self.base_dir / "medical_discoveries_complete.json"
        self.elements_file = self.base_dir / "nobel_elements.json"
        self.thermoml_dir = self.base_dir / "ThermoML.v2020-09-30"
        
        # Documentación
        self.docs_files = [
            self.base_dir / "README.md",
            self.base_dir / "README_DISCOVERIES.md",
            self.base_dir / "QUICKSTART.md",
            self.base_dir / "INTEGRACION.md"
        ]
        
        # Configuración de embeddings
        self.embedding_model = "sentence-transformers/all-MiniLM-L6-v2"
        self.chunk_size = 512
        self.chunk_overlap = 50
        
        # Configuración de Vector DB
        self.vector_db_type = "chroma"  # Opciones: chroma, faiss, qdrant
        self.vector_collection_name = "grandes_hitos_ciencia"
        
        # Configuración de Graph DB
        self.graph_db_type = "kuzu"  # Opciones: kuzu, neo4j, neptune
        self.graph_db_path = self.index_dir / "knowledge_graph"
        
        # Crear directorios si no existen
        self._create_directories()
    
    def _create_directories(self):
        """Crear directorios necesarios"""
        for directory in [self.index_dir, self.cache_dir, self.data_dir]:
            directory.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Directorios RAG creados en: {self.base_dir}")
    
    def get_dataset_info(self) -> Dict[str, Any]:
        """Obtener información de datasets disponibles"""
        datasets = {}
        
        # Nobel
        if self.nobel_file.exists():
            with open(self.nobel_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                datasets['nobel'] = {
                    'file': str(self.nobel_file),
                    'count': data.get('metadata', {}).get('total_laureates', 0),
                    'type': 'structured'
                }
        
        # Descubrimientos
        if self.discoveries_file.exists():
            with open(self.discoveries_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                datasets['discoveries'] = {
                    'file': str(self.discoveries_file),
                    'count': data.get('metadata', {}).get('total_discoveries', 0),
                    'type': 'structured'
                }
        
        # Médicos
        if self.medical_file.exists():
            with open(self.medical_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                datasets['medical'] = {
                    'file': str(self.medical_file),
                    'count': data.get('metadata', {}).get('total_articles', 0),
                    'type': 'structured'
                }
        
        # ThermoML
        if self.thermoml_dir.exists():
            json_count = sum(1 for _ in self.thermoml_dir.rglob('*.json'))
            datasets['thermoml'] = {
                'dir': str(self.thermoml_dir),
                'count': json_count,
                'type': 'structured'
            }
        
        # Documentación
        doc_count = sum(1 for f in self.docs_files if f.exists())
        datasets['documentation'] = {
            'files': [str(f) for f in self.docs_files if f.exists()],
            'count': doc_count,
            'type': 'unstructured'
        }
        
        return datasets
    
    def validate_setup(self) -> bool:
        """Validar que la configuración sea correcta"""
        issues = []
        
        # Verificar archivos principales
        if not self.nobel_file.exists():
            issues.append(f"Falta archivo: {self.nobel_file}")
        
        if not self.discoveries_file.exists():
            issues.append(f"Falta archivo: {self.discoveries_file}")
        
        if not self.thermoml_dir.exists():
            issues.append(f"Falta directorio: {self.thermoml_dir}")
        
        # Verificar directorios creados
        if not self.index_dir.exists():
            issues.append(f"No se pudo crear: {self.index_dir}")
        
        if issues:
            logger.error("Problemas de configuración encontrados:")
            for issue in issues:
                logger.error(f"  - {issue}")
            return False
        
        logger.info("✅ Configuración RAG validada correctamente")
        return True
    
    def __repr__(self):
        return f"RAGConfig(base_dir={self.base_dir})"


class DatasetLoader:
    """Cargador de datasets para el sistema RAG"""
    
    def __init__(self, config: RAGConfig):
        self.config = config
        self.datasets = {}
    
    def load_all(self) -> Dict[str, Any]:
        """Cargar todos los datasets disponibles"""
        logger.info("Cargando datasets...")
        
        # Cargar Nobel
        if self.config.nobel_file.exists():
            self.datasets['nobel'] = self._load_json(self.config.nobel_file)
            logger.info(f"  ✓ Nobel: {len(self.datasets['nobel'].get('laureates', []))} laureados")
        
        # Cargar Descubrimientos
        if self.config.discoveries_file.exists():
            self.datasets['discoveries'] = self._load_json(self.config.discoveries_file)
            logger.info(f"  ✓ Descubrimientos cargados")
        
        # Cargar Médicos
        if self.config.medical_file.exists():
            self.datasets['medical'] = self._load_json(self.config.medical_file)
            logger.info(f"  ✓ Descubrimientos médicos cargados")
        
        # Cargar Elementos
        if self.config.elements_file.exists():
            self.datasets['elements'] = self._load_json(self.config.elements_file)
            logger.info(f"  ✓ Elementos químicos cargados")
        
        logger.info(f"✅ {len(self.datasets)} datasets cargados exitosamente")
        return self.datasets
    
    def _load_json(self, filepath: Path) -> Dict:
        """Cargar archivo JSON"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error cargando {filepath}: {e}")
            return {}
    
    def get_dataset(self, name: str) -> Optional[Dict]:
        """Obtener un dataset específico"""
        return self.datasets.get(name)


# Funciones de utilidad
def initialize_rag_system(base_dir: Optional[str] = None) -> tuple:
    """
    Inicializar el sistema RAG completo
    
    Returns:
        tuple: (config, loader) - Configuración y cargador de datos
    """
    print("🚀 Inicializando Sistema RAG - Grandes Hitos de la Ciencia")
    print("=" * 60)
    
    # Crear configuración
    config = RAGConfig(base_dir)
    
    # Validar setup
    if not config.validate_setup():
        raise RuntimeError("La configuración RAG no es válida. Revisa los logs.")
    
    # Obtener info de datasets
    datasets_info = config.get_dataset_info()
    print("\n📊 Datasets disponibles:")
    for name, info in datasets_info.items():
        print(f"  • {name.upper()}: {info.get('count', 0)} registros")
    
    # Crear cargador
    loader = DatasetLoader(config)
    
    print("\n✅ Sistema RAG inicializado correctamente")
    print(f"📁 Directorio base: {config.base_dir}")
    print(f"📁 Índices: {config.index_dir}")
    print("=" * 60)
    
    return config, loader


if __name__ == "__main__":
    # Test de configuración
    try:
        config, loader = initialize_rag_system()
        
        # Cargar datasets
        print("\n🔄 Cargando datasets...")
        datasets = loader.load_all()
        
        print("\n📈 Resumen:")
        print(f"  Total datasets cargados: {len(datasets)}")
        print(f"  Vector DB: {config.vector_db_type}")
        print(f"  Graph DB: {config.graph_db_type}")
        print(f"  Modelo embeddings: {config.embedding_model}")
        
    except Exception as e:
        logger.error(f"Error en inicialización: {e}")
        raise
