"""
CLI para Query Engine - Interfaz de línea de comandos
Grandes Hitos de la Ciencia

Script de línea de comandos para ejecutar consultas RAG desde terminal o VS Code Extension.

Uso:
    python query_engine.py --query "Marie Curie" --mode hybrid --top-k 5 --json

Autor: Sistema RAG - Grandes Hitos de la Ciencia
Versión: 1.0
"""

import argparse
import json
import sys
from pathlib import Path

# Asegurar que imports locales funcionen
sys.path.insert(0, str(Path(__file__).parent))

from query_engine import HybridQueryEngine, QueryMode
from rag_setup import initialize_rag_system


def parse_args():
    """Parsear argumentos de línea de comandos"""
    parser = argparse.ArgumentParser(
        description='Motor de consultas RAG para Grandes Hitos de la Ciencia'
    )
    
    parser.add_argument(
        '--query', '-q',
        type=str,
        required=True,
        help='Texto de la consulta'
    )
    
    parser.add_argument(
        '--mode', '-m',
        type=str,
        default='hybrid',
        choices=['vector', 'graph', 'hybrid'],
        help='Modo de búsqueda (default: hybrid)'
    )
    
    parser.add_argument(
        '--top-k', '-k',
        type=int,
        default=5,
        help='Número de resultados a retornar (default: 5)'
    )
    
    parser.add_argument(
        '--json',
        action='store_true',
        help='Salida en formato JSON (para VS Code Extension)'
    )
    
    parser.add_argument(
        '--vector-weight',
        type=float,
        default=0.6,
        help='Peso para resultados vectoriales (default: 0.6)'
    )
    
    parser.add_argument(
        '--graph-weight',
        type=float,
        default=0.4,
        help='Peso para resultados de grafo (default: 0.4)'
    )
    
    return parser.parse_args()


def result_to_dict(result):
    """Convertir QueryResult a diccionario serializable"""
    return {
        'content': result.content,
        'score': result.score,
        'source': result.source,
        'metadata': result.metadata,
        'retrieval_mode': result.retrieval_mode
    }


def hybrid_result_to_dict(result):
    """Convertir HybridResult a diccionario serializable"""
    return {
        'query': result.query,
        'vector_results': [result_to_dict(r) for r in result.vector_results],
        'graph_results': [result_to_dict(r) for r in result.graph_results],
        'combined_results': [result_to_dict(r) for r in result.combined_results],
        'total_results': result.total_results
    }


def main():
    """Función principal CLI"""
    args = parse_args()
    
    try:
        # Inicializar sistema RAG
        if not args.json:
            print("🔧 Inicializando sistema RAG...")
        
        config, _ = initialize_rag_system()
        engine = HybridQueryEngine(config)
        
        # Mapear modo
        mode_map = {
            'vector': QueryMode.VECTOR_ONLY,
            'graph': QueryMode.GRAPH_ONLY,
            'hybrid': QueryMode.HYBRID
        }
        mode = mode_map[args.mode]
        
        # Ejecutar consulta
        if not args.json:
            print(f"\n🔍 Consultando: '{args.query}'")
            print(f"   Modo: {args.mode} | Top-K: {args.top_k}\n")
        
        result = engine.query(
            query_text=args.query,
            mode=mode,
            top_k=args.top_k,
            vector_weight=args.vector_weight,
            graph_weight=args.graph_weight
        )
        
        # Salida
        if args.json:
            # JSON para VS Code Extension
            output = hybrid_result_to_dict(result)
            print(json.dumps(output, ensure_ascii=False, indent=2))
        else:
            # Formato humano para terminal
            print(engine.format_results(result))
        
        return 0
        
    except Exception as e:
        if args.json:
            error_output = {
                'error': str(e),
                'query': args.query,
                'total_results': 0
            }
            print(json.dumps(error_output, ensure_ascii=False))
        else:
            print(f"❌ Error: {e}", file=sys.stderr)
        
        return 1


if __name__ == "__main__":
    sys.exit(main())
