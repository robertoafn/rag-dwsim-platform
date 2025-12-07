#!/usr/bin/env python3
"""
Materials Project API Fetcher - Full Database
==============================================
Extrae la base de datos COMPLETA de materiales desde Materials Project API (MIT/DOE)
para integrar con el sistema de Grandes Hitos de la Ciencia.

Base de datos: ~155,000 materiales computacionales

Propiedades disponibles:
- Estructura cristalina
- Energia de formacion
- Band gap (semiconductores)
- Densidad
- Estabilidad termodinamica

Autor: Roberto Andres Flores Nunez
Fecha: 2025-12-06
"""

import json
import os
import sys
import time
from pathlib import Path
from datetime import datetime

# API Configuration
API_KEY = "9IdnZczG22b7iYbAlhzJEp8Dg2F0yDjc"
BASE_URL = "https://api.materialsproject.org"

# Output directory
OUTPUT_DIR = Path(__file__).parent
MATERIALS_FILE = OUTPUT_DIR / "materials_database.json"
CHECKPOINT_FILE = OUTPUT_DIR / "fetch_checkpoint.json"


def check_dependencies():
    """Verificar dependencias instaladas"""
    try:
        import requests
        return True
    except ImportError:
        print("[!] Instalando requests...")
        os.system(f"{sys.executable} -m pip install requests -q")
        return True


def save_checkpoint(offset: int, materials: list):
    """Guardar checkpoint para reanudar"""
    with open(CHECKPOINT_FILE, 'w') as f:
        json.dump({'offset': offset, 'count': len(materials)}, f)


def load_checkpoint() -> tuple:
    """Cargar checkpoint si existe"""
    if CHECKPOINT_FILE.exists():
        with open(CHECKPOINT_FILE, 'r') as f:
            data = json.load(f)
            return data.get('offset', 0), data.get('count', 0)
    return 0, 0


def fetch_materials_full(api_key: str, limit: int = None) -> list:
    """
    Fetch ALL materials from Materials Project API v2
    Soporta checkpoints para reanudar descargas interrumpidas
    """
    import requests
    
    headers = {
        "X-API-KEY": api_key,
        "accept": "application/json"
    }
    
    materials = []
    
    # Campos a solicitar (API v2 usa _fields) - optimizado para velocidad
    fields = [
        "material_id",
        "formula_pretty",
        "chemsys",
        "nelements",
        "elements",
        "nsites",
        "volume",
        "density",
        "symmetry",
        "formation_energy_per_atom",
        "energy_above_hull",
        "is_stable",
        "band_gap",
        "is_metal",
        "is_magnetic",
        "total_magnetization",
        "theoretical"
    ]
    
    # Cargar checkpoint si existe
    start_offset, prev_count = load_checkpoint()
    
    # Limite por defecto: toda la base de datos (~155,000)
    if limit is None:
        limit = 200000  # Margen para cubrir todo
    
    print(f"\n{'='*60}")
    print("  MATERIALS PROJECT API - Extraccion COMPLETA")
    print(f"{'='*60}")
    print(f"  Endpoint: {BASE_URL}")
    print(f"  Objetivo: Base de datos completa (~155,000 materiales)")
    if start_offset > 0:
        print(f"  Reanudando desde: {start_offset:,}")
    print(f"{'='*60}\n")
    
    # Paginar resultados - usar lotes mas grandes
    per_page = 1000  # Maximo permitido por la API
    offset = start_offset
    total_fetched = 0
    consecutive_errors = 0
    max_errors = 5
    
    while True:
        if limit and total_fetched >= limit:
            break
            
        url = f"{BASE_URL}/materials/summary/"
        
        # API v2 usa _fields, _limit, _skip
        params = {
            "_fields": ",".join(fields),
            "_limit": per_page,
            "_skip": offset
        }
        
        try:
            response = requests.get(url, headers=headers, params=params, timeout=120)
            
            if response.status_code == 200:
                data = response.json()
                batch = data.get("data", [])
                
                if not batch:
                    print(f"\n  [INFO] Fin de la base de datos alcanzado")
                    break
                
                materials.extend(batch)
                total_fetched += len(batch)
                offset += len(batch)
                consecutive_errors = 0
                
                # Progreso
                pct = (total_fetched / 155000) * 100
                print(f"  [OK] {total_fetched:,} materiales ({pct:.1f}%)   ", end="\r")
                
                # Guardar checkpoint cada 10,000
                if total_fetched % 10000 == 0:
                    save_checkpoint(offset, materials)
                
            elif response.status_code == 401:
                print(f"\n  [ERROR] API Key invalida")
                break
            elif response.status_code == 429:
                print(f"\n  [WARN] Rate limit alcanzado - esperando 30s...")
                time.sleep(30)
                consecutive_errors += 1
                continue
            else:
                print(f"\n  [ERROR] HTTP {response.status_code}")
                consecutive_errors += 1
                if consecutive_errors >= max_errors:
                    print(f"  [!] Demasiados errores consecutivos, guardando progreso...")
                    save_checkpoint(offset, materials)
                    break
                time.sleep(5)
                continue
                
        except requests.exceptions.Timeout:
            print(f"\n  [WARN] Timeout - reintentando en 10s...")
            consecutive_errors += 1
            time.sleep(10)
            continue
        except Exception as e:
            print(f"\n  [ERROR] {str(e)}")
            consecutive_errors += 1
            if consecutive_errors >= max_errors:
                save_checkpoint(offset, materials)
                break
            time.sleep(5)
            continue
    
    # Limpiar checkpoint al terminar exitosamente
    if CHECKPOINT_FILE.exists() and total_fetched > 0:
        CHECKPOINT_FILE.unlink()
    
    print(f"\n  [OK] Total materiales descargados: {len(materials):,}")
    return materials


def process_materials(raw_materials: list) -> dict:
    """
    Procesar materiales crudos en formato estructurado
    """
    print("\n  Procesando materiales...")
    
    processed = {
        "metadata": {
            "source": "Materials Project API",
            "api_version": "v2",
            "extraction_date": datetime.now().isoformat(),
            "total_materials": 0,
            "categories": {}
        },
        "materials": []
    }
    
    # Categorias por tipo
    categories = {
        "metals": 0,
        "semiconductors": 0,
        "insulators": 0,
        "magnetic": 0,
        "stable": 0,
        "theoretical": 0
    }
    
    # Estadisticas de elementos
    element_counts = {}
    
    for mat in raw_materials:
        try:
            # Extraer datos
            material_id = mat.get("material_id", "")
            formula = mat.get("formula_pretty", "")
            elements = mat.get("elements", [])
            
            # Symmetry info
            symmetry = mat.get("symmetry", {}) or {}
            crystal_system = symmetry.get("crystal_system", "Unknown")
            space_group = symmetry.get("symbol", "")
            
            # Propiedades
            band_gap = mat.get("band_gap", None)
            formation_energy = mat.get("formation_energy_per_atom", None)
            energy_above_hull = mat.get("energy_above_hull", None)
            density = mat.get("density", None)
            volume = mat.get("volume", None)
            
            # Clasificacion
            is_metal = mat.get("is_metal", False)
            is_magnetic = mat.get("is_magnetic", False)
            is_stable = mat.get("is_stable", False)
            is_theoretical = mat.get("theoretical", False)
            
            # Categorizar
            if is_metal:
                categories["metals"] += 1
                material_type = "metal"
            elif band_gap and band_gap > 0:
                if band_gap < 3.0:
                    categories["semiconductors"] += 1
                    material_type = "semiconductor"
                else:
                    categories["insulators"] += 1
                    material_type = "insulator"
            else:
                material_type = "unknown"
            
            if is_magnetic:
                categories["magnetic"] += 1
            if is_stable:
                categories["stable"] += 1
            if is_theoretical:
                categories["theoretical"] += 1
            
            # Contar elementos
            for elem in elements:
                element_counts[elem] = element_counts.get(elem, 0) + 1
            
            # Crear registro procesado
            processed_material = {
                "id": material_id,
                "formula": formula,
                "elements": elements,
                "n_elements": mat.get("nelements", len(elements)),
                "n_sites": mat.get("nsites", 0),
                "type": material_type,
                "crystal_system": crystal_system,
                "space_group": space_group,
                "properties": {
                    "band_gap_eV": band_gap,
                    "formation_energy_eV_atom": formation_energy,
                    "energy_above_hull_eV_atom": energy_above_hull,
                    "density_g_cm3": density,
                    "volume_A3": volume,
                    "total_magnetization": mat.get("total_magnetization")
                },
                "flags": {
                    "is_metal": is_metal,
                    "is_magnetic": is_magnetic,
                    "is_stable": is_stable,
                    "is_theoretical": is_theoretical
                }
            }
            
            processed["materials"].append(processed_material)
            
        except Exception as e:
            continue
    
    # Actualizar metadata
    processed["metadata"]["total_materials"] = len(processed["materials"])
    processed["metadata"]["categories"] = categories
    processed["metadata"]["top_elements"] = dict(
        sorted(element_counts.items(), key=lambda x: x[1], reverse=True)[:20]
    )
    
    return processed


def relate_to_nobel(materials: dict, nobel_file: Path) -> dict:
    """
    Relacionar materiales con descubrimientos Nobel
    """
    print("  Relacionando con Premios Nobel...")
    
    # Elementos descubiertos por laureados Nobel
    nobel_elements = {}
    
    if nobel_file.exists():
        with open(nobel_file, 'r', encoding='utf-8') as f:
            nobel_data = json.load(f)
            
        for item in nobel_data:
            elem = item.get("element", "").capitalize()
            symbol = item.get("symbol", "")
            nobel_info = item.get("nobel", {})
            
            if nobel_info:
                if symbol:
                    nobel_elements[symbol] = {
                        "element": elem,
                        "laureate": nobel_info.get("laureate", ""),
                        "year": nobel_info.get("year", ""),
                        "motivation": nobel_info.get("motivation", "")[:200]
                    }
    
    # Relacionar materiales
    nobel_related_count = 0
    
    for mat in materials["materials"]:
        mat_elements = mat.get("elements", [])
        nobel_relations = []
        
        for elem in mat_elements:
            if elem in nobel_elements:
                nobel_relations.append(nobel_elements[elem])
        
        if nobel_relations:
            mat["nobel_relations"] = nobel_relations
            nobel_related_count += 1
    
    materials["metadata"]["nobel_related"] = nobel_related_count
    print(f"  [OK] {nobel_related_count:,} materiales relacionados con Nobel")
    
    return materials


def save_materials(data: dict, output_file: Path):
    """Guardar datos en JSON"""
    print(f"\n  Guardando en: {output_file.name}")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    size_mb = output_file.stat().st_size / (1024 * 1024)
    print(f"  [OK] Tamano: {size_mb:.2f} MB")


def print_summary(data: dict):
    """Imprimir resumen de datos"""
    meta = data["metadata"]
    cats = meta.get("categories", {})
    
    print(f"\n{'='*60}")
    print("  RESUMEN DE EXTRACCION")
    print(f"{'='*60}")
    print(f"  Total materiales: {meta['total_materials']:,}")
    print(f"\n  Por tipo:")
    print(f"    - Metales: {cats.get('metals', 0):,}")
    print(f"    - Semiconductores: {cats.get('semiconductors', 0):,}")
    print(f"    - Aislantes: {cats.get('insulators', 0):,}")
    print(f"    - Magneticos: {cats.get('magnetic', 0):,}")
    print(f"    - Estables: {cats.get('stable', 0):,}")
    print(f"    - Teoricos: {cats.get('theoretical', 0):,}")
    
    print(f"\n  Top 10 elementos:")
    top_elements = list(meta.get("top_elements", {}).items())[:10]
    for elem, count in top_elements:
        print(f"    - {elem}: {count:,} materiales")
    
    print(f"\n  Nobel relacionados: {meta.get('nobel_related', 0):,}")
    print(f"{'='*60}\n")


def main():
    """Funcion principal - Descarga base de datos completa"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Materials Project API Fetcher')
    parser.add_argument('--limit', type=int, default=None, 
                        help='Limite de materiales (default: todos ~155,000)')
    parser.add_argument('--quick', action='store_true',
                        help='Descarga rapida (10,000 materiales)')
    args = parser.parse_args()
    
    check_dependencies()
    
    # Determinar limite
    if args.quick:
        limit = 10000
    else:
        limit = args.limit  # None = todos
    
    # Fetch datos - base de datos completa
    raw_materials = fetch_materials_full(API_KEY, limit=limit)
    
    if not raw_materials:
        print("[ERROR] No se obtuvieron materiales")
        return 1
    
    # Procesar
    processed = process_materials(raw_materials)
    
    # Relacionar con Nobel
    nobel_file = OUTPUT_DIR.parent / "nobel_elements.json"
    if nobel_file.exists():
        processed = relate_to_nobel(processed, nobel_file)
    
    # Guardar
    save_materials(processed, MATERIALS_FILE)
    
    # Resumen
    print_summary(processed)
    
    print("[OK] Extraccion completada exitosamente")
    return 0


if __name__ == "__main__":
    sys.exit(main())
