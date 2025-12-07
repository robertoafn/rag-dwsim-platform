#!/usr/bin/env python3
"""
Science Assistant - Asistente Cientifico Interactivo
Grandes Hitos de la Ciencia - Primera Aplicacion RAG de Valor

Este asistente responde preguntas sobre:
- Premios Nobel y laureados
- Descubrimientos cientificos historicos
- Propiedades termofisicas de compuestos (ThermoML)
- Materiales computacionales (Materials Project)
- Relaciones entre elementos y descubrimientos Nobel

Uso:
    python science_assistant.py                    # Modo interactivo
    python science_assistant.py --query "pregunta" # Consulta directa
    python science_assistant.py --web              # Interfaz web

Autor: Roberto Andres Flores Nunez
Fecha: Diciembre 6, 2025
Version: 1.1
"""

import json
import os
import sys
import re
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from collections import defaultdict
import argparse

# Configurar encoding para Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# =============================================================================
# CONFIGURACION
# =============================================================================

BASE_DIR = Path(__file__).parent
DATA_FILES = {
    'nobel': BASE_DIR / 'nobel_laureates_complete.json',
    'discoveries': BASE_DIR / 'discoveries_complete.json',
    'medical': BASE_DIR / 'medical_discoveries_complete.json',
    'elements': BASE_DIR / 'nobel_elements.json',
    'thermoml': BASE_DIR / 'dwsim_integration' / 'thermoml_compounds_full.json',  # Base expandida
    'materials': BASE_DIR / 'materials_project' / 'materials_database.json',
    'oqmd': BASE_DIR / 'oqmd' / 'oqmd_database.json'  # OQMD - 7,000+ materiales DFT
}


# =============================================================================
# MODELOS DE DATOS
# =============================================================================

@dataclass
class SearchResult:
    """Resultado de busqueda"""
    title: str
    content: str
    source: str
    score: float
    metadata: Dict[str, Any]


class ScienceKnowledgeBase:
    """Base de conocimiento cientifica unificada"""
    
    def __init__(self):
        self.nobel_laureates: List[Dict] = []
        self.discoveries: Dict[str, List[Dict]] = {}
        self.medical_articles: Dict[str, List[Dict]] = {}
        self.elements: List[Dict] = []
        self.thermoml_compounds: Dict[str, Dict] = {}
        self.materials: List[Dict] = []  # Materials Project
        self.oqmd_materials: List[Dict] = []  # OQMD
        self.stats: Dict[str, int] = {}
        
    def load_all(self):
        """Cargar todos los datasets"""
        print("\n" + "="*60)
        print("    CARGANDO BASE DE CONOCIMIENTO CIENTIFICA")
        print("="*60)
        
        # Nobel
        if DATA_FILES['nobel'].exists():
            with open(DATA_FILES['nobel'], 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.nobel_laureates = data.get('laureates', [])
                self.stats['nobel'] = len(self.nobel_laureates)
                print(f"  [OK] Nobel: {self.stats['nobel']} laureados")
        
        # Descubrimientos
        if DATA_FILES['discoveries'].exists():
            with open(DATA_FILES['discoveries'], 'r', encoding='utf-8') as f:
                data = json.load(f)
                for cat in ['scientific_discoveries', 'inventions', 'mathematical_discoveries', 'astronomical_discoveries']:
                    self.discoveries[cat] = data.get(cat, [])
                total = sum(len(v) for v in self.discoveries.values())
                self.stats['discoveries'] = total
                print(f"  [OK] Descubrimientos: {total}")
        
        # Medical
        if DATA_FILES['medical'].exists():
            with open(DATA_FILES['medical'], 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.medical_articles = data.get('data', {})
                total = sum(len(v) for v in self.medical_articles.values())
                self.stats['medical'] = total
                print(f"  [OK] Articulos medicos: {total}")
        
        # Elements
        if DATA_FILES['elements'].exists():
            with open(DATA_FILES['elements'], 'r', encoding='utf-8') as f:
                self.elements = json.load(f)
                self.stats['elements'] = len(self.elements)
                print(f"  [OK] Elementos quimicos: {self.stats['elements']}")
        
        # ThermoML - cargar compuestos expandidos (8,539 compuestos)
        if DATA_FILES['thermoml'].exists():
            try:
                with open(DATA_FILES['thermoml'], 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    compounds_list = data.get('compounds', [])
                    for c in compounds_list:
                        name = c.get('name', '')
                        if name:
                            self.thermoml_compounds[name] = {
                                'formula': c.get('formula', ''),
                                'cas': c.get('cas_number', ''),
                                'smiles': c.get('smiles', ''),
                                'inchi': c.get('inchi', ''),
                                'n_sources': c.get('n_sources', 0),
                                'doi_refs': c.get('doi_refs', [])
                            }
                    self.stats['thermoml'] = len(self.thermoml_compounds)
                print(f"  [OK] ThermoML: {self.stats.get('thermoml', 0):,} compuestos")
            except Exception as e:
                print(f"  [!] ThermoML: Error cargando ({e})")
                self.stats['thermoml'] = 0
        
        # Materials Project - base completa (154,879 materiales)
        if DATA_FILES['materials'].exists():
            try:
                with open(DATA_FILES['materials'], 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Cargar todos los materiales en memoria
                    self.materials = data.get('materials', [])
                    self.stats['materials'] = len(self.materials)
                print(f"  [OK] Materials Project: {self.stats['materials']:,} materiales")
            except Exception as e:
                print(f"  [!] Materials: Error cargando ({e})")
                self.stats['materials'] = 0
        
        # OQMD - Open Quantum Materials Database (7,000+ materiales DFT)
        if DATA_FILES['oqmd'].exists():
            try:
                with open(DATA_FILES['oqmd'], 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.oqmd_materials = data.get('materials', [])
                    self.stats['oqmd'] = len(self.oqmd_materials)
                print(f"  [OK] OQMD: {self.stats['oqmd']:,} materiales DFT")
            except Exception as e:
                print(f"  [!] OQMD: Error cargando ({e})")
                self.stats['oqmd'] = 0
        
        print("="*60)
        total = sum(self.stats.values())
        print(f"  TOTAL: {total:,} entidades cargadas")
        print("="*60 + "\n")
        
        return self


class ScienceAssistant:
    """Asistente cientifico con busqueda semantica simple"""
    
    def __init__(self, kb: ScienceKnowledgeBase):
        self.kb = kb
        self.search_history: List[Tuple[str, List[SearchResult]]] = []
        
    def search(self, query: str, top_k: int = 5) -> List[SearchResult]:
        """Buscar en toda la base de conocimiento"""
        results = []
        query_lower = query.lower()
        query_words = set(query_lower.split())
        
        # Buscar en Nobel
        results.extend(self._search_nobel(query_lower, query_words))
        
        # Buscar en Descubrimientos
        results.extend(self._search_discoveries(query_lower, query_words))
        
        # Buscar en Elementos
        results.extend(self._search_elements(query_lower, query_words))
        
        # Buscar en Medical
        results.extend(self._search_medical(query_lower, query_words))
        
        # Buscar en ThermoML
        results.extend(self._search_thermoml(query_lower, query_words))
        
        # Buscar en Materials Project
        results.extend(self._search_materials(query_lower, query_words))
        
        # Buscar en OQMD
        results.extend(self._search_oqmd(query_lower, query_words))
        
        # Ordenar por score y retornar top_k
        results.sort(key=lambda x: x.score, reverse=True)
        top_results = results[:top_k]
        
        # Guardar en historial
        self.search_history.append((query, top_results))
        
        return top_results
    
    def _calculate_score(self, text: str, query: str, query_words: set) -> float:
        """Calcular score de relevancia simple"""
        text_lower = text.lower()
        score = 0.0
        
        # Match exacto de query
        if query in text_lower:
            score += 1.0
        
        # Match de palabras individuales
        text_words = set(text_lower.split())
        common = query_words & text_words
        if query_words:
            score += len(common) / len(query_words) * 0.5
        
        return score
    
    def _search_nobel(self, query: str, query_words: set) -> List[SearchResult]:
        """Buscar en laureados Nobel"""
        results = []
        
        for laureate in self.kb.nobel_laureates:
            name = laureate.get('name', '')
            field = laureate.get('field_of_work', '')
            prizes = laureate.get('prizes', [])
            
            # Crear texto para matching
            text = f"{name} {field} "
            for p in prizes:
                text += f"{p.get('prize', '')} {p.get('motivation', '')} {p.get('year', '')} "
            
            score = self._calculate_score(text, query, query_words)
            
            if score > 0:
                # Formatear contenido
                prizes_text = '\n'.join([
                    f"  - {p.get('prize', 'Nobel')} ({p.get('year', '?')}): {(p.get('motivation') or 'N/A')[:100]}..."
                    for p in prizes[:3]
                ])
                
                content = f"""Laureado Nobel: {name}
Campo: {field}
Nacimiento: {laureate.get('birth_place', 'Desconocido')} ({laureate.get('birth_date', '?')})
Ciudadania: {laureate.get('citizenship', 'Desconocida')}

Premios:
{prizes_text}"""
                
                results.append(SearchResult(
                    title=f"Nobel: {name}",
                    content=content,
                    source="nobel_laureates_complete.json",
                    score=score,
                    metadata={'type': 'nobel', 'wikidata_id': laureate.get('wikidata_id')}
                ))
        
        return results
    
    def _search_discoveries(self, query: str, query_words: set) -> List[SearchResult]:
        """Buscar en descubrimientos"""
        results = []
        
        for category, discoveries in self.kb.discoveries.items():
            for disc in discoveries:
                label = disc.get('label', '')
                discoverer = disc.get('discoverer', '')
                field = disc.get('field', '')
                
                text = f"{label} {discoverer} {field} {disc.get('date', '')}"
                score = self._calculate_score(text, query, query_words)
                
                if score > 0:
                    content = f"""Descubrimiento: {label}
Categoria: {category.replace('_', ' ').title()}
Descubridor: {discoverer}
Fecha: {disc.get('date', 'Desconocida')}
Campo: {field}
Ubicacion: {disc.get('location', 'Desconocida')}"""
                    
                    results.append(SearchResult(
                        title=f"Descubrimiento: {label}",
                        content=content,
                        source="discoveries_complete.json",
                        score=score,
                        metadata={'type': 'discovery', 'category': category}
                    ))
        
        return results
    
    def _search_elements(self, query: str, query_words: set) -> List[SearchResult]:
        """Buscar en elementos quimicos"""
        results = []
        
        for elem in self.kb.elements:
            name = elem.get('element', elem.get('name', ''))
            symbol = elem.get('symbol', '')
            discoverer = elem.get('discoverer', '')
            
            text = f"{name} {symbol} {discoverer} {elem.get('discovery_year', '')}"
            score = self._calculate_score(text, query, query_words)
            
            if score > 0:
                # Check Nobel relation
                nobel_info = elem.get('nobel', {})
                nobel_text = ""
                if nobel_info:
                    nobel_text = f"\nPremio Nobel: {nobel_info.get('laureate', 'N/A')} ({nobel_info.get('year', '?')})"
                    nobel_text += f"\n  Motivo: {nobel_info.get('motivation', 'N/A')[:100]}..."
                
                content = f"""Elemento Quimico: {name} ({symbol})
Numero Atomico: {elem.get('atomic_number', '?')}
Descubridor: {discoverer}
Ano descubrimiento: {elem.get('discovery_year', 'Desconocido')}{nobel_text}"""
                
                results.append(SearchResult(
                    title=f"Elemento: {name} ({symbol})",
                    content=content,
                    source="nobel_elements.json",
                    score=score + 0.1,  # Boost elementos
                    metadata={'type': 'element', 'symbol': symbol}
                ))
        
        return results
    
    def _search_medical(self, query: str, query_words: set) -> List[SearchResult]:
        """Buscar en articulos medicos"""
        results = []
        
        for category, articles in self.kb.medical_articles.items():
            for article in articles[:50]:  # Limitar por categoria
                title = article.get('title', '')
                abstract = article.get('abstract', '')
                
                text = f"{title} {abstract[:200]} {category}"
                score = self._calculate_score(text, query, query_words)
                
                if score > 0:
                    authors = ', '.join(article.get('authors', [])[:3])
                    content = f"""Articulo Medico: {title}
Categoria: {category.replace('_', ' ').title()}
Autores: {authors}
Revista: {article.get('journal', 'N/A')}
Fecha: {article.get('publication_date', 'N/A')}

Resumen: {abstract[:300]}..."""
                    
                    results.append(SearchResult(
                        title=f"Medical: {title[:50]}...",
                        content=content,
                        source="medical_discoveries_complete.json",
                        score=score,
                        metadata={'type': 'medical', 'pmid': article.get('pmid')}
                    ))
        
        return results
    
    def _search_thermoml(self, query: str, query_words: set) -> List[SearchResult]:
        """Buscar en compuestos ThermoML (8,539 compuestos)"""
        results = []
        
        for name, compound in self.kb.thermoml_compounds.items():
            formula = compound.get('formula', '')
            
            text = f"{name} {formula}"
            score = self._calculate_score(text, query, query_words)
            
            if score > 0:
                n_sources = compound.get('n_sources', 0)
                cas = compound.get('cas', '')
                
                # Info adicional
                info_parts = []
                if cas:
                    info_parts.append(f"CAS: {cas}")
                if n_sources:
                    info_parts.append(f"Fuentes: {n_sources} archivos")
                info_text = " | ".join(info_parts) if info_parts else ""
                
                content = f"""Compuesto ThermoML: {name}
Fórmula: {formula}
{info_text}
Base de datos: NIST ThermoML v2020-09-30 (propiedades termofísicas experimentales)
Propiedades disponibles: densidad, viscosidad, conductividad térmica, presión de vapor, etc."""
                
                results.append(SearchResult(
                    title=f"Compuesto: {name}",
                    content=content,
                    source="thermoml_compounds_full.json",
                    score=score * (1 + min(n_sources / 1000, 1)),  # Boost por popularidad
                    metadata={'type': 'thermoml', 'formula': formula, 'n_sources': n_sources}
                ))
        
        return results
    
    def _search_materials(self, query: str, query_words: set) -> List[SearchResult]:
        """Buscar en Materials Project (154,879 materiales)"""
        results = []
        
        # Búsqueda optimizada por elementos
        query_upper = query.upper()
        query_words_upper = {w.upper() for w in query_words}
        candidates = []
        
        # Detectar símbolos de elementos en la query (1-2 letras mayúscula)
        element_symbols = set()
        for word in query_words_upper:
            if len(word) <= 2 and word.isalpha():
                element_symbols.add(word.capitalize())
        
        for mat in self.kb.materials:
            formula = mat.get('formula', '')
            elements = set(mat.get('elements', []))
            
            # Match por fórmula exacta o parcial
            if query_upper in formula.upper():
                candidates.append((mat, 2.0))  # Alta prioridad
                continue
            
            # Match por elementos (todos los elementos de la query deben estar)
            if element_symbols and element_symbols.issubset(elements):
                candidates.append((mat, 1.5))
                continue
                
            # Match parcial por elementos
            if element_symbols and element_symbols & elements:
                candidates.append((mat, 1.0))
                continue
            
            if len(candidates) >= 500:
                break
        
        # Si no hay matches directos, buscar por tipo
        if not candidates:
            mat_type_keywords = {'metal', 'semiconductor', 'insulator', 'magnetic', 'stable'}
            if query_words & mat_type_keywords:
                for mat in self.kb.materials[:5000]:
                    candidates.append((mat, 0.5))
        
        # Ordenar por prioridad
        candidates.sort(key=lambda x: x[1], reverse=True)
        
        for mat, priority in candidates[:100]:
            formula = mat.get('formula', '')
            elements = mat.get('elements', [])
            mat_type = mat.get('type', '')
            crystal = mat.get('crystal_system', '')
            
            text = f"{formula} {' '.join(elements)} {mat_type} {crystal}"
            score = self._calculate_score(text, query, query_words) + (priority * 0.1)
            
            if score > 0:
                props = mat.get('properties', {})
                flags = mat.get('flags', {})
                
                # Formatear propiedades
                band_gap = props.get('band_gap_eV')
                density = props.get('density_g_cm3')
                formation_e = props.get('formation_energy_eV_atom')
                
                props_lines = []
                if band_gap is not None:
                    props_lines.append(f"  Band Gap: {band_gap:.3f} eV")
                if density is not None:
                    props_lines.append(f"  Densidad: {density:.3f} g/cm3")
                if formation_e is not None:
                    props_lines.append(f"  Energia formacion: {formation_e:.3f} eV/atom")
                
                flags_text = []
                if flags.get('is_metal'):
                    flags_text.append("Metal")
                if flags.get('is_magnetic'):
                    flags_text.append("Magnetico")
                if flags.get('is_stable'):
                    flags_text.append("Estable")
                
                content = f"""Material: {formula}
ID: {mat.get('id', 'N/A')}
Tipo: {mat_type.capitalize()}
Sistema cristalino: {crystal}
Elementos: {', '.join(elements)}
Propiedades:
{chr(10).join(props_lines) if props_lines else '  (No disponibles)'}
Caracteristicas: {', '.join(flags_text) if flags_text else 'N/A'}"""
                
                results.append(SearchResult(
                    title=f"Material: {formula}",
                    content=content,
                    source="materials_database.json",
                    score=score + 0.05,  # Boost materiales
                    metadata={'type': 'material', 'id': mat.get('id')}
                ))
        
        return results
    
    def _search_oqmd(self, query: str, query_words: set) -> List[SearchResult]:
        """Buscar en OQMD (7,000+ materiales DFT)"""
        results = []
        
        query_upper = query.upper()
        
        # Detectar símbolos de elementos (1-2 letras)
        element_symbols = set()
        for word in query_words:
            if len(word) <= 2 and word.isalpha():
                element_symbols.add(word.capitalize())
        
        candidates = []
        
        for mat in self.kb.oqmd_materials:
            formula = mat.get('formula', '')
            elements = set(mat.get('elements', []))
            
            # Match por fórmula
            if query_upper in formula.upper():
                candidates.append((mat, 2.0))
                continue
            
            # Match por elementos
            if element_symbols and element_symbols.issubset(elements):
                candidates.append((mat, 1.5))
                continue
            
            # Match parcial
            if element_symbols and element_symbols & elements:
                candidates.append((mat, 1.0))
                continue
            
            if len(candidates) >= 200:
                break
        
        # Búsqueda por tipo de material
        mat_types = {'metal', 'semiconductor', 'insulator', 'semimetal'}
        if query_words & mat_types:
            target_type = (query_words & mat_types).pop()
            for mat in self.kb.oqmd_materials:
                if mat.get('material_type') == target_type:
                    candidates.append((mat, 1.0))
                if len(candidates) >= 200:
                    break
        
        candidates.sort(key=lambda x: x[1], reverse=True)
        
        for mat, priority in candidates[:50]:
            formula = mat.get('formula', '')
            elements = mat.get('elements', [])
            mat_type = mat.get('material_type', 'unknown')
            spacegroup = mat.get('spacegroup', '')
            
            text = f"{formula} {' '.join(elements)} {mat_type}"
            score = self._calculate_score(text, query, query_words) + (priority * 0.1)
            
            if score > 0:
                # Propiedades OQMD
                formation_e = mat.get('formation_energy_eV')
                band_gap = mat.get('band_gap_eV')
                volume = mat.get('volume_A3')
                is_stable = mat.get('is_stable', False)
                
                props_lines = []
                if formation_e is not None:
                    props_lines.append(f"  Energía formación: {formation_e:.4f} eV/atom")
                if band_gap is not None:
                    props_lines.append(f"  Band Gap: {band_gap:.3f} eV")
                if volume is not None:
                    props_lines.append(f"  Volumen celda: {volume:.2f} Å³")
                
                content = f"""Material OQMD: {formula}
ID: oqmd-{mat.get('oqmd_id', 'N/A')}
Tipo: {mat_type.capitalize()}
Grupo espacial: {spacegroup}
Prototipo: {mat.get('prototype', 'N/A')}
Elementos: {', '.join(elements)}
Estable: {'Sí' if is_stable else 'No'}
Propiedades DFT:
{chr(10).join(props_lines) if props_lines else '  (No disponibles)'}
Fuente: OQMD (http://oqmd.org)"""
                
                results.append(SearchResult(
                    title=f"OQMD: {formula}",
                    content=content,
                    source="oqmd_database.json",
                    score=score + 0.03,
                    metadata={'type': 'oqmd', 'id': mat.get('oqmd_id')}
                ))
        
        return results
    
    def answer(self, query: str) -> str:
        """Generar respuesta completa a una pregunta"""
        results = self.search(query, top_k=5)
        
        if not results:
            return f"""
No encontre resultados para: "{query}"

Sugerencias:
- Intenta con palabras clave mas especificas
- Busca nombres de cientificos (ej: "Marie Curie", "Einstein")
- Busca elementos quimicos (ej: "Radio", "Hafnio", "Argon")
- Busca descubrimientos (ej: "penicilina", "ADN", "relatividad")
"""
        
        # Construir respuesta
        response = []
        response.append("="*60)
        response.append(f"  RESULTADOS PARA: {query}")
        response.append("="*60)
        response.append(f"  Encontrados: {len(results)} resultados relevantes\n")
        
        for i, result in enumerate(results, 1):
            response.append(f"\n[{i}] {result.title}")
            response.append("-" * 50)
            response.append(result.content)
            response.append(f"\n  Fuente: {result.source} | Score: {result.score:.2f}")
        
        response.append("\n" + "="*60)
        
        return '\n'.join(response)
    
    def get_stats(self) -> str:
        """Obtener estadisticas del sistema"""
        lines = []
        lines.append("\n" + "="*60)
        lines.append("  ESTADISTICAS DEL SISTEMA RAG")
        lines.append("="*60)
        
        for source, count in self.kb.stats.items():
            lines.append(f"  {source.upper():.<20} {count:>10,} registros")
        
        total = sum(self.kb.stats.values())
        lines.append("-"*40)
        lines.append(f"  {'TOTAL':.<20} {total:>10,} registros")
        lines.append("="*60)
        lines.append(f"\n  Consultas realizadas: {len(self.search_history)}")
        
        return '\n'.join(lines)


# =============================================================================
# INTERFAZ DE USUARIO
# =============================================================================

def print_welcome():
    """Mostrar mensaje de bienvenida"""
    print("""
    ============================================================
    
        ASISTENTE CIENTIFICO INTERACTIVO
        Grandes Hitos de la Ciencia
        
        Sistema RAG con busqueda semantica sobre:
        - Premios Nobel (660+ laureados)
        - Descubrimientos cientificos (1000+ registros)
        - Articulos medicos (395+ publicaciones)
        - Elementos quimicos (118 elementos)
        - Propiedades termofisicas (ThermoML/NIST)
        
    ============================================================
    
    Comandos especiales:
        /stats   - Ver estadisticas del sistema
        /help    - Ver ayuda
        /clear   - Limpiar pantalla
        /exit    - Salir
        
    Ejemplos de consultas:
        > Marie Curie
        > Radio elemento
        > penicilina descubrimiento
        > Einstein relatividad
        > vacunas COVID
        > metano propiedades
        
    ============================================================
    """)


def interactive_mode(assistant: ScienceAssistant):
    """Modo interactivo del asistente"""
    print_welcome()
    
    while True:
        try:
            query = input("\n> ").strip()
            
            if not query:
                continue
            
            # Comandos especiales
            if query.lower() == '/exit':
                print("\n  Hasta pronto!\n")
                break
            
            if query.lower() == '/stats':
                print(assistant.get_stats())
                continue
            
            if query.lower() == '/help':
                print_welcome()
                continue
            
            if query.lower() == '/clear':
                os.system('cls' if os.name == 'nt' else 'clear')
                continue
            
            # Buscar y responder
            response = assistant.answer(query)
            print(response)
            
        except KeyboardInterrupt:
            print("\n\n  Interrumpido. Usa /exit para salir.\n")
        except Exception as e:
            print(f"\n  Error: {e}\n")


def main():
    """Funcion principal"""
    parser = argparse.ArgumentParser(
        description='Asistente Cientifico Interactivo - Grandes Hitos de la Ciencia'
    )
    
    parser.add_argument(
        '--query', '-q',
        type=str,
        help='Consulta directa (sin modo interactivo)'
    )
    
    parser.add_argument(
        '--top-k', '-k',
        type=int,
        default=5,
        help='Numero de resultados (default: 5)'
    )
    
    parser.add_argument(
        '--json',
        action='store_true',
        help='Salida en formato JSON'
    )
    
    parser.add_argument(
        '--stats',
        action='store_true',
        help='Mostrar estadisticas y salir'
    )
    
    args = parser.parse_args()
    
    # Cargar base de conocimiento
    kb = ScienceKnowledgeBase().load_all()
    assistant = ScienceAssistant(kb)
    
    # Modo estadisticas
    if args.stats:
        print(assistant.get_stats())
        return 0
    
    # Modo consulta directa
    if args.query:
        results = assistant.search(args.query, top_k=args.top_k)
        
        if args.json:
            output = {
                'query': args.query,
                'results': [
                    {
                        'title': r.title,
                        'content': r.content,
                        'source': r.source,
                        'score': r.score,
                        'metadata': r.metadata
                    }
                    for r in results
                ]
            }
            print(json.dumps(output, ensure_ascii=False, indent=2))
        else:
            print(assistant.answer(args.query))
        
        return 0
    
    # Modo interactivo
    interactive_mode(assistant)
    return 0


if __name__ == "__main__":
    sys.exit(main())
