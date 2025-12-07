# Guía de Integración - Grandes Hitos de la Ciencia

## Resumen de Datos Disponibles

✅ **660 laureados** de Premios Nobel de Ciencias  
✅ **1000+ descubrimientos** científicos, inventos, teoremas y objetos astronómicos  
✅ **395+ artículos** médicos en 10 categorías especializadas  
✅ **11,923 datasets** termofísicos experimentales (ThermoML) 🆕  
✅ **654 con coordenadas geográficas** de nacimiento  
✅ **26 mujeres** (3.9%) vs **633 hombres** (95.9%) en Nobel  
✅ Datos desde **siglo XIX** hasta **2020s**

## Estructura de Archivos

```
Grandes hitos de la ciencia/
├── fetch_nobel_data.py                  # Script extracción Nobel
├── fetch_scientific_discoveries.py       # Script extracción descubrimientos
├── fetch_medical_discoveries.py          # Script extracción medicina
├── analyze_discoveries.py                # Análisis integrado
├── analyze_nobel.py                     # Análisis Nobel
├── nobel_laureates_complete.json         # Datos completos Nobel (660+)
├── discoveries_complete.json             # Descubrimientos (1000+)
├── medical_discoveries_complete.json     # Medicina (395+)
├── discoveries_analysis_report.json      # Reporte análisis
├── nobel_birthplaces.geojson             # Coordenadas para mapas
├── nobel_elements.json                   # Elementos + Nobel
├── discoveries/                          # Descubrimientos organizados
├── ThermoML.v2020-09-30/                 # 11,923 datasets termofísicos
└── README.md                            # Documentación
```

## Casos de Uso Interoperables

### 1. Integración con Tabla Periódica y Descubrimientos

```python
import json

# Cargar datos Nobel
with open('nobel_laureates_complete.json', 'r', encoding='utf-8') as f:
    nobel_data = json.load(f)

# Cargar descubrimientos científicos
with open('discoveries_complete.json', 'r', encoding='utf-8') as f:
    discoveries = json.load(f)

# Cargar elementos químicos
with open('nobel_elements.json', 'r', encoding='utf-8') as f:
    elements = json.load(f)

# Cruce: Premios Nobel relacionados con elementos químicos
for laureate in nobel_data['laureates']:
    for prize in laureate['prizes']:
        motivation = prize.get('motivation', '').lower()
        
        # Buscar menciones de elementos
        for element in elements:
            if element['name'].lower() in motivation:
                print(f"{laureate['name']}: {element['name']} en {prize['year']}")

# Cruce: Descubrimientos con Nobel
for discovery in discoveries.get('discoveries', []):
    discoverer = discovery.get('discoverer', '')
    # Buscar si el descubridor ganó Nobel
    for laureate in nobel_data['laureates']:
        if laureate['name'].lower() in discoverer.lower():
            print(f"Descubrimiento con Nobel: {discovery['label']} - {laureate['name']}")
```

### 2. Visualización Geográfica

```python
import folium

# Crear mapa de lugares de nacimiento
m = folium.Map(location=[20, 0], zoom_start=2)

for laureate in nobel_data['laureates']:
    if laureate.get('birth_coords'):
        coords = laureate['birth_coords']
        prizes = ', '.join([p['prize'] for p in laureate['prizes']])
        
        folium.Marker(
            location=[coords['lat'], coords['lon']],
            popup=f"{laureate['name']}<br>{prizes}",
            icon=folium.Icon(color='green' if laureate['gender'] == 'femenino' else 'blue')
        ).add_to(m)

m.save('nobel_map.html')
```

### 3. Análisis Temporal con Mapas Históricos

```python
from datetime import datetime

# Integrar con mapas históricos
historical_maps = [1700, 1715, 1783, 1800, 1815, 1880, 1900, 1914, 1920, 1930, 1938, 1945, 1960, 1994, 2000]

def get_closest_map(year):
    return min(historical_maps, key=lambda x: abs(x - year))

# Agrupar laureados por mapa histórico
by_map = {}
for laureate in nobel_data['laureates']:
    birth_year = laureate['demographics'].get('birth_year')
    if birth_year:
        map_year = get_closest_map(birth_year)
        if map_year not in by_map:
            by_map[map_year] = []
        by_map[map_year].append(laureate)

print(f"Mapa 1880: {len(by_map[1880])} laureados nacidos cerca de esa época")
```

### 4. Análisis de Género por Época

```python
from collections import defaultdict

# Evolución de participación femenina
by_decade_gender = defaultdict(lambda: {'M': 0, 'F': 0})

for laureate in nobel_data['laureates']:
    for prize in laureate['prizes']:
        year = prize.get('year')
        if year:
            decade = (int(year) // 10) * 10
            gender = 'F' if laureate['gender'] == 'femenino' else 'M'
            by_decade_gender[decade][gender] += 1

# Imprimir evolución
for decade in sorted(by_decade_gender.keys()):
    total = by_decade_gender[decade]['M'] + by_decade_gender[decade]['F']
    female_pct = (by_decade_gender[decade]['F'] / total * 100) if total > 0 else 0
    print(f"{decade}s: {female_pct:.1f}% mujeres")
```

### 5. Exportación para Power BI / Tableau

```python
import csv

# Generar CSV plano
with open('nobel_flat.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=[
        'nombre', 'genero', 'premio', 'año_premio', 
        'año_nacimiento', 'año_muerte', 'edad_muerte',
        'siglo_nacimiento', 'decada_nacimiento',
        'pais_nacimiento', 'lat', 'lon',
        'motivacion'
    ])
    writer.writeheader()
    
    for laureate in nobel_data['laureates']:
        for prize in laureate['prizes']:
            coords = laureate.get('birth_coords', {})
            writer.writerow({
                'nombre': laureate['name'],
                'genero': laureate.get('gender', 'desconocido'),
                'premio': prize.get('prize', ''),
                'año_premio': prize.get('year', ''),
                'año_nacimiento': laureate['demographics'].get('birth_year', ''),
                'año_muerte': laureate['demographics'].get('death_year', ''),
                'edad_muerte': laureate['demographics'].get('age_at_death', ''),
                'siglo_nacimiento': laureate['demographics'].get('birth_century', ''),
                'decada_nacimiento': laureate['demographics'].get('birth_decade', ''),
                'pais_nacimiento': laureate.get('citizenship', ''),
                'lat': coords.get('lat', '') if coords else '',
                'lon': coords.get('lon', '') if coords else '',
                'motivacion': prize.get('motivation', '')
            })
```

### 6. API REST con Flask

```python
from flask import Flask, jsonify, request

app = Flask(__name__)

# Cargar datos al iniciar
with open('PremiosNobel/nobel_laureates_complete.json', 'r', encoding='utf-8') as f:
    nobel_data = json.load(f)

@app.route('/api/laureates')
def get_laureates():
    # Filtros opcionales
    gender = request.args.get('gender')
    prize = request.args.get('prize')
    min_year = request.args.get('min_year', type=int)
    max_year = request.args.get('max_year', type=int)
    
    results = nobel_data['laureates']
    
    if gender:
        results = [l for l in results if l.get('gender') == gender]
    
    if prize:
        results = [l for l in results 
                  if any(prize.lower() in p.get('prize', '').lower() 
                        for p in l['prizes'])]
    
    if min_year:
        results = [l for l in results 
                  if l['demographics'].get('birth_year', 0) >= min_year]
    
    if max_year:
        results = [l for l in results 
                  if l['demographics'].get('birth_year', 9999) <= max_year]
    
    return jsonify({
        'total': len(results),
        'laureates': results[:100]  # Limitar a 100
    })

@app.route('/api/stats')
def get_stats():
    return jsonify(nobel_data['statistics'])

if __name__ == '__main__':
    app.run(debug=True, port=5001)
```

### 7. Análisis de Redes de Colaboración

```python
import networkx as nx

# Crear grafo de colaboración
G = nx.Graph()

# Agregar nodos (laureados)
for laureate in nobel_data['laureates']:
    G.add_node(laureate['wikidata_id'], 
               name=laureate['name'],
               gender=laureate['gender'])

# Conectar co-ganadores del mismo premio
from collections import defaultdict
by_prize_year = defaultdict(list)

for laureate in nobel_data['laureates']:
    for prize in laureate['prizes']:
        key = (prize.get('prize'), prize.get('year'))
        by_prize_year[key].append(laureate['wikidata_id'])

# Agregar aristas entre co-ganadores
for (prize, year), ids in by_prize_year.items():
    if len(ids) > 1:
        for i in range(len(ids)):
            for j in range(i+1, len(ids)):
                G.add_edge(ids[i], ids[j], prize=prize, year=year)

print(f"Nodos: {G.number_of_nodes()}")
print(f"Conexiones: {G.number_of_edges()}")
```

### 8. Integración de Datos Termofísicos (ThermoML) 🆕

```python
import json
import os
from collections import defaultdict

# Analizar datasets ThermoML
thermoml_dir = 'ThermoML.v2020-09-30'
publisher_stats = defaultdict(int)

# Contar datasets por editorial (DOI)
for publisher in ['10.1007', '10.1016', '10.1021']:
    publisher_path = os.path.join(thermoml_dir, publisher)
    if os.path.exists(publisher_path):
        json_files = [f for f in os.listdir(publisher_path) if f.endswith('.json')]
        publisher_stats[publisher] = len(json_files)
        print(f"{publisher}: {len(json_files)} datasets")

# Cargar un dataset de ejemplo
example_path = os.path.join(thermoml_dir, '10.1007', 's10765-005-5566-6.json')
if os.path.exists(example_path):
    with open(example_path, 'r', encoding='utf-8') as f:
        thermo_data = json.load(f)
        print(f"\nEstructura del dataset: {list(thermo_data.keys())}")

# Integración con Nobel de Química
chemistry_nobel = [l for l in nobel_data['laureates'] 
                   if any('Química' in p.get('prize', '') 
                         for p in l['prizes'])]

print(f"\nNobel de Química: {len(chemistry_nobel)}")
print("Potencial para relacionar con propiedades termofísicas")
```

### 9. Análisis Integrado de Múltiples Fuentes

```python
import json

# Cargar todos los datasets
with open('nobel_laureates_complete.json', 'r', encoding='utf-8') as f:
    nobel = json.load(f)

with open('discoveries_complete.json', 'r', encoding='utf-8') as f:
    discoveries = json.load(f)

with open('medical_discoveries_complete.json', 'r', encoding='utf-8') as f:
    medical = json.load(f)

# Estadísticas generales
print("=== GRANDES HITOS DE LA CIENCIA ===")
print(f"Laureados Nobel: {nobel['metadata']['total_laureates']}")
print(f"Descubrimientos: {discoveries['metadata']['total_discoveries']}")
print(f"Artículos médicos: {medical['metadata']['total_articles']}")
print(f"Datasets ThermoML: 11,923")
print(f"\nTOTAL: ~14,978 registros científicos")

# Análisis temporal cruzado
timeline = defaultdict(lambda: {'nobel': 0, 'discoveries': 0, 'medical': 0})

# Contar por década
for laureate in nobel['laureates']:
    for prize in laureate['prizes']:
        if prize.get('year'):
            decade = (int(prize['year']) // 10) * 10
            timeline[decade]['nobel'] += 1

for discovery in discoveries.get('scientific_discoveries', []):
    if discovery.get('date'):
        year = int(discovery['date'][:4])
        decade = (year // 10) * 10
        timeline[decade]['discoveries'] += 1

for article in medical.get('data', {}).get('vaccines', []):
    if article.get('publication_date'):
        year = int(article['publication_date'][:4])
        decade = (year // 10) * 10
        timeline[decade]['medical'] += 1

print("\n=== TIMELINE POR DÉCADA ===")
for decade in sorted(timeline.keys()):
    print(f"{decade}s: Nobel={timeline[decade]['nobel']}, "
          f"Descubrimientos={timeline[decade]['discoveries']}, "
          f"Médico={timeline[decade]['medical']}")
```

## Campos Disponibles para Integración

### Premios Nobel

| Campo | Tipo | Uso |
|-------|------|-----|
| `wikidata_id` | string | ID único para cruce con otros datos |
| `name` | string | Búsqueda por nombre |
| `gender` | string | Análisis de género |
| `birth_date` | ISO date | Cálculos temporales |
| `birth_coords` | {lat, lon} | Mapas, visualizaciones geo |
| `demographics.birth_decade` | number | Agrupación temporal |
| `demographics.lived_centuries` | array | Análisis histórico |
| `prizes[].motivation` | string | Análisis textual, NLP |
| `citizenship` | string | Análisis por país |

### Descubrimientos Científicos

| Campo | Tipo | Uso |
|-------|------|-----|
| `wikidata_id` | string | ID único Wikidata |
| `label` | string | Nombre del descubrimiento |
| `discoverer` | string | Nombre del descubridor |
| `date` | ISO date | Fecha del descubrimiento |
| `field` | string | Campo científico |
| `location` | string | Lugar del descubrimiento |
| `category` | string | Tipo (descubrimiento/invento/teorema) |

### Descubrimientos Médicos

| Campo | Tipo | Uso |
|-------|------|-----|
| `title` | string | Título del artículo |
| `authors` | array | Lista de autores |
| `publication_date` | ISO date | Fecha de publicación |
| `journal` | string | Revista científica |
| `doi` | string | Identificador DOI |
| `pmid` | string | PubMed ID |
| `mesh_terms` | array | Términos MeSH |
| `category` | string | Categoría médica |

### ThermoML Database 🆕

| Campo | Tipo | Uso |
|-------|------|-----|
| DOI | string | Identificador de publicación |
| Formato | XML/JSON | Datos estructurados IUPAC |
| Propiedades | varies | Densidad, viscosidad, entalpía, etc. |
| Compuestos | object | Compuestos puros o mezclas |
| Condiciones | object | Temperatura, presión |
| Referencias | object | Bibliografía completa |

## Consultas SQL (si se importa a base de datos)

```sql
-- Mujeres por década de premio
SELECT 
    FLOOR(year / 10) * 10 AS decade,
    COUNT(*) AS women_count
FROM nobel_flat
WHERE genero = 'femenino'
GROUP BY decade
ORDER BY decade;

-- Países con más premios
SELECT 
    pais_nacimiento,
    COUNT(DISTINCT nombre) AS laureates,
    COUNT(*) AS total_prizes
FROM nobel_flat
WHERE pais_nacimiento IS NOT NULL
GROUP BY pais_nacimiento
ORDER BY laureates DESC
LIMIT 10;

-- Longevidad promedio por tipo de premio
SELECT 
    premio,
    AVG(edad_muerte) AS avg_age,
    MIN(edad_muerte) AS min_age,
    MAX(edad_muerte) AS max_age
FROM nobel_flat
WHERE edad_muerte IS NOT NULL
GROUP BY premio;
```

## Próximos Desarrollos

### Análisis Termofísico 🆕
- [ ] Parser completo de archivos XML ThermoML
- [ ] Extracción de propiedades específicas por compuesto
- [ ] Integración con Nobel de Química (relación compuestos-laureados)
- [ ] Exportación a formatos de simulación (ASPEN, CHEMCAD, DWSIM)
- [ ] Visualización de tendencias en propiedades termofísicas

### Integraciones Adicionales
- [ ] Dashboard interactivo con Plotly/Dash
- [ ] Integración con datos de publicaciones científicas
- [ ] Análisis de citas y impacto
- [ ] Predicción de futuros ganadores con ML
- [ ] Timeline animado de descubrimientos
- [ ] Comparación con datos de elementos químicos

### Machine Learning con ThermoML
- [ ] Predicción de propiedades termofísicas con ML
- [ ] Modelos de ecuaciones de estado basados en datos experimentales
- [ ] Detección de anomalías en datasets experimentales

## Contacto e Interoperabilidad

Este proyecto está diseñado para ser **plug-and-play** con cualquier proyecto que necesite:
- Datos biográficos de científicos
- Información geográfica histórica
- Análisis de género en ciencia
- Visualizaciones temporales
- Datos para machine learning
- **Propiedades termofísicas experimentales** 🆕
- **Datos para simulación de procesos industriales** 🆕

Los datos están en formato JSON/XML estándar y pueden ser importados a:
- Python (json, pandas, lxml)
- R (jsonlite, xml2)
- JavaScript (fetch/axios)
- Bases de datos (MongoDB, PostgreSQL)
- Herramientas BI (Power BI, Tableau)
- **Simuladores de procesos (ASPEN Plus, CHEMCAD, DWSIM)** 🆕

---

**Proyecto**: Grandes Hitos de la Ciencia  
**Última actualización**: Diciembre 6, 2025  
**Versión**: 2.1 (Integración ThermoML)  

**¡Explora, integra y analiza los grandes descubrimientos de la historia! 🔬🏆🌟🌡️**
