# 🌟 Grandes Hitos de la Ciencia

## Digitalización de Descubrimientos Históricos y Datos Termofísicos

> **Misión**: Digitalizar los descubrimientos que cambiaron el mundo, desde los Premios Nobel hasta datos termofísicos experimentales, integrando herramientas digitales modernas para análisis, investigación y preservación del conocimiento científico.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Status](https://img.shields.io/badge/Status-Active-success.svg)]()
[![Data Sources](https://img.shields.io/badge/Sources-7+-green.svg)]()
[![ThermoML](https://img.shields.io/badge/ThermoML-8,539%20compounds-orange.svg)]()
[![Materials Project](https://img.shields.io/badge/Materials%20Project-154,879-blueviolet.svg)]()
[![OQMD](https://img.shields.io/badge/OQMD-7,000-red.svg)]()
[![Total Entities](https://img.shields.io/badge/Total-171,502%20entities-brightgreen.svg)]()

---

## 📋 Visión General del Proyecto

Este repositorio integra múltiples fuentes de datos científicas para crear un **archivo digital completo** de:

1. **Premios Nobel** (1901-presente) - 660+ laureados en Ciencias
2. **Descubrimientos Científicos** - Física, Química, Biología, Matemáticas, Astronomía
3. **Descubrimientos Médicos** - Avances en medicina, genoma, vacunas, tratamientos
4. **Elementos Químicos** - Historia del descubrimiento de los 118 elementos
5. **ThermoML Database** - 8,539 compuestos con propiedades termofísicas experimentales
6. **🆕 Materials Project** - 154,879 materiales computacionales (MIT/DOE)
7. **🆕 OQMD** - 7,000+ materiales DFT (Open Quantum Materials Database)

### 🎯 Objetivos Principales

- ✅ **Digitalizar** descubrimientos históricos que transformaron el mundo
- ✅ **Integrar** múltiples bases de datos científicas confiables (Nobel, Wikidata, PubMed, NIST-TRC)
- ✅ **Analizar** patrones, conexiones y tendencias históricas
- ✅ **Preservar** conocimiento científico y datos experimentales con herramientas modernas
- 📊 **Visualizar** el progreso científico a través del tiempo
- 🔬 **Facilitar** acceso a datos termofísicos para investigación e ingeniería

---

## 📁 Estructura del Repositorio

```
Grandes hitos de la ciencia/
│
├── 📜 SCRIPTS DE EXTRACCIÓN
│   ├── fetch_nobel_data.py              # Extrae datos de Premios Nobel
│   ├── fetch_scientific_discoveries.py   # Extrae descubrimientos (Wikidata)
│   ├── fetch_medical_discoveries.py      # Extrae descubrimientos médicos (PubMed)
│   └── fetch_nobel.py                    # Script legacy
│
├── 📈 SCRIPTS DE ANÁLISIS
│   ├── analyze_discoveries.py            # Análisis integrado completo
│   └── analyze_nobel.py                  # Análisis específico de Nobel
│
├── 📊 DATASETS GENERADOS
│   ├── nobel_laureates_complete.json     # 660+ laureados Nobel
│   ├── discoveries_complete.json         # 1000+ descubrimientos científicos
│   ├── medical_discoveries_complete.json # 395+ artículos médicos
│   ├── discoveries_analysis_report.json  # Reporte de análisis integrado
│   ├── nobel_birthplaces.geojson         # Coordenadas geográficas
│   └── nobel_elements.json               # Elementos + Nobel relacionados
│
├── 📂 SUBDIRECTORIOS
│   ├── discoveries/                      # Descubrimientos organizados por categoría
│   │   ├── scientific_discoveries.json   # ~500 descubrimientos
│   │   ├── inventions.json               # ~500 inventos
│   │   ├── mathematical_discoveries.json # ~300 teoremas
│   │   ├── astronomical_discoveries.json # ~300 objetos
│   │   └── medical/                      # 8 subcategorías médicas
│   │
│   ├── ThermoML.v2020-09-30/            # Base de datos termofísica NIST-TRC
│   │   ├── ThermoML.xsd                 # Esquema XML oficial (IUPAC)
│   │   └── 10.1007/, 10.1016/, 10.1021/ # 11,923 datasets organizados por DOI
│   │
│   ├── materials_project/ 🆕            # Materials Project (MIT/DOE)
│   │   ├── fetch_materials.py           # Descargador API
│   │   └── materials_database.json      # 154,879 materiales (110 MB)
│   │
│   ├── oqmd/ 🆕                         # Open Quantum Materials Database
│   │   ├── fetch_oqmd.py                # Descargador API REST
│   │   └── oqmd_database.json           # 7,000+ materiales DFT
│   │
│   ├── dwsim_integration/               # Integración con DWSIM
│   │   ├── thermoml_compounds_full.json # 8,539 compuestos procesados
│   │   ├── dwsim_property_database.json # Mapeo propiedades DWSIM
│   │   └── integration_report.md        # Reporte de integración
│   │
│   └── Descubrimiento y premios nobel de elementos/
│       └── [26 Premios Nobel relacionados con elementos químicos]
│
└── 📚 DOCUMENTACIÓN
    ├── README.md                         # Este archivo
    ├── README_DISCOVERIES.md             # Documentación completa
    ├── QUICKSTART.md                     # Guía rápida de 3 pasos
    └── INTEGRACION.md                    # Guía de integración
```

### 📊 Datasets Principales

#### 🏆 Premios Nobel (660+ registros)

- **Información Personal**
  - Nombre completo, género
  - Fechas de nacimiento y muerte
  - Ciudadanía, campo de trabajo

- **Datos Geográficos**
  - Lugar de nacimiento (con coordenadas GPS)
  - Lugar(es) de residencia
  - Lugar de muerte

- **Análisis Temporal**
  - Décadas, siglos vividos
  - Edad al recibir el premio
  - Tendencias históricas

- **Premios**
  - Categoría (Física/Química/Medicina)
  - Año del premio
  - Motivación oficial (español/inglés)
  - Conexión con descubrimientos

### 🔬 Descubrimientos Científicos (1000+ registros)

**Categorías**:
- Descubrimientos científicos generales
- Inventos tecnológicos e históricos
- Teoremas y conjeturas matemáticas
- Objetos astronómicos

**Integración con Nobel**: Identifica descubridores que ganaron Premio Nobel

### 🏥 Descubrimientos Médicos (395+ artículos)

**10 Categorías especializadas**:
1. Nobel en Medicina
2. Vacunas
3. Antibióticos
4. DNA y Genética
5. Imagenología Médica
6. Técnicas Quirúrgicas
7. Farmacología
8. Investigación del Cáncer
9. Neurociencia
10. Inmunología

### 🌡️ ThermoML Database (11,923 datasets) 🆕

**Base de datos de propiedades termofísicas experimentales** del NIST Thermodynamics Research Center (TRC):

**Características**:
- **Formato**: XML + JSON (pares complementarios)
- **Estándar**: ThermoML v4.0 (IUPAC)
- **Fuentes**: Revistas científicas indexadas (Springer, Elsevier, ACS)
- **DOI**: Organizados por identificador digital de publicación

**Tipos de propiedades medidas**:
- 🌡️ Densidad, viscosidad, conductividad térmica
- ⚗️ Entalpía de formación/reacción
- 💧 Presión de vapor, puntos de ebullición/fusión
- 🔬 Capacidad calorífica, velocidad del sonido
- ⚖️ Equilibrio de fases, solubilidad
- 🧪 Constantes de equilibrio químico

**Aplicaciones**:
- Diseño de procesos industriales
- Simulación de propiedades de materiales
- Desarrollo de ecuaciones de estado
- Validación de modelos teóricos
- Ingeniería química y de procesos

**Estructura de datos**:
- Compuestos puros y mezclas
- Condiciones experimentales (T, P)
- Incertidumbres experimentales
- Referencias bibliográficas completas
- Metadatos de autores e instituciones

### 🔬 Materials Project (154,879 materiales) 🆕

**Base de datos de materiales computacionales** del MIT y DOE:

**Propiedades DFT disponibles**:
- ⚡ Band gap (metales, semiconductores, aislantes)
- 🔥 Energía de formación por átomo (eV/atom)
- 📊 Densidad (g/cm³)
- 🔮 Sistema cristalino y grupo espacial
- 🧲 Propiedades magnéticas
- ⚖️ Estabilidad termodinámica

**Clasificación automática**:
- Metales (band gap = 0)
- Semiconductores (band gap < 3 eV)
- Aislantes (band gap ≥ 3 eV)

### ⚛️ OQMD - Open Quantum Materials Database (7,000+ materiales) 🆕

**Base de datos DFT abierta** de Northwestern University:

**Propiedades calculadas**:
- 🔥 Energía de formación (eV/atom)
- ⚡ Band gap electrónico (eV)
- 📐 Volumen de celda unitaria (Å³)
- 🔮 Grupo espacial y prototipo estructural
- ⚖️ Estabilidad (energía respecto al hull)

**Integración ICSD**: Incluye referencias a estructuras experimentales

---

## 📈 Capacidades de Análisis

### Análisis Temporal
- Evolución de descubrimientos por década/siglo
- Tendencias en categorías Nobel
- Patrones históricos de innovación

### Análisis Geográfico
- Mapas de lugares de nacimiento de laureados
- Centros de investigación históricos
- Distribución global de descubrimientos

### Análisis de Conexiones
- Overlap entre Nobel y descubrimientos
- Redes de colaboración científica
- Impacto de descubrimientos en premios

---

## 🛠️ Scripts y Herramientas

### Scripts de Extracción

| Script | Fuente | Output | Registros |
|--------|--------|--------|-----------||
| `fetch_nobel_data.py` | Nobel API + Wikidata | `nobel_laureates_complete.json` | 660+ |
| `fetch_scientific_discoveries.py` | Wikidata SPARQL | `discoveries_complete.json` | 1000+ |
| `fetch_medical_discoveries.py` | PubMed/NCBI | `medical_discoveries_complete.json` | 395+ |
| **ThermoML Database** 🆕 | NIST-TRC | `ThermoML.v2020-09-30/` | **11,923** |

### Scripts de Análisis

| Script | Función | Output |
|--------|---------|--------|
| `analyze_discoveries.py` | Análisis integrado completo | `discoveries_analysis_report.json` |
| `analyze_nobel.py` | Análisis específico de Nobel | Estadísticas en consola |

---

## 📚 Documentación Completa

- **[README_DISCOVERIES.md](README_DISCOVERIES.md)**: Documentación completa del proyecto expandido
- **[QUICKSTART.md](QUICKSTART.md)**: Guía rápida de 3 pasos
- **[INTEGRACION.md](INTEGRACION.md)**: Cómo integrar con otros proyectos
- **[Descubrimiento y premios nobel de elementos/](Descubrimiento%20y%20premios%20nobel%20de%20elementos/)**: Dataset elementos químicos

---

## 🎯 Casos de Uso

### 1. Investigación Histórica
Analizar patrones en descubrimientos científicos a través del tiempo

### 2. Educación
Material educativo sobre historia de la ciencia y Premios Nobel

### 3. Visualización de Datos
Crear mapas, timelines y gráficos interactivos

### 4. Análisis de Redes
Estudiar colaboraciones y conexiones entre científicos

### 5. Machine Learning
Dataset para predicción de impacto científico

### 6. Ingeniería y Simulación 🆕
Acceso a propiedades termofísicas para diseño de procesos industriales

### 7. Investigación en Termodinámica 🆕
Validación de modelos teóricos con datos experimentales certificados

---

## 🤖 Sistema RAG - Asistente Inteligente

### Hybrid GraphRAG con VS Code Extension

**Nuevo en v2.1**: Sistema de búsqueda avanzada que combina:
- 🔮 **Vector RAG**: Búsqueda semántica con embeddings (ChromaDB + LlamaIndex)
- 🕸️ **Graph RAG**: Navegación estructural por relaciones (KuzuDB)
- 🎯 **Fusión Híbrida**: Re-ranking ponderado de resultados

### VS Code Extension: `@ciencia`

Chat Participant con 5 comandos especializados:

```bash
@ciencia /nobel_analysis física cuántica
@ciencia /discovery_timeline vacunas siglo XX
@ciencia /thermoml_lookup densidad agua
@ciencia /graph_explore Marie Curie
@ciencia /medical_research cáncer inmunoterapia
```

**Características**:
- Consultas en lenguaje natural
- Búsqueda híbrida configurable (vector + grafo)
- 3,200+ chunks indexados
- 2,500+ nodos en grafo de conocimiento
- CI/CD automático para actualizar índices

**Ver documentación completa**: [RAG_ARCHITECTURE.md](RAG_ARCHITECTURE.md)

**Instalación rápida**:
```bash
# Instalar dependencias Python
pip install -r requirements-rag.txt

# Construir índices
python graph_builder.py
python vector_indexer.py

# Instalar extensión VS Code
cd .vscode-extension
npm install && npm run compile
vsce package
code --install-extension grandes-hitos-ciencia-1.0.0.vsix
```

---

## 🔜 Roadmap

### Fase 1: Recopilación de Datos ✅
- [x] Extracción Nobel, científica y médica
- [x] **Integración ThermoML Database (11,923 datasets)** 🆕
- [x] Organización por DOI de publicaciones
- [x] Documentación completa

### Fase 2: Sistema RAG Híbrido ✅ **NUEVO**
- [x] Construcción de grafo de conocimiento (2,500+ nodos)
- [x] Indexación vectorial con ChromaDB (3,200+ chunks)
- [x] Motor de consultas híbrido (vector + graph)
- [x] VS Code Extension con Chat Participant
- [x] CI/CD automatizado para actualización de índices

### Próxima Fase: Análisis Termofísico 🔄
- [ ] Script de análisis de propiedades ThermoML
- [ ] Integración ThermoML con Nobel de Química
- [ ] Visualización de datos termofísicos
- [ ] Exportación a formatos de simulación (ASPEN, CHEMCAD)

### Fase Futura: Expansión
- [ ] IEEE Xplore (invenciones tecnológicas)
- [ ] USPTO (patentes históricas)
- [ ] NASA/ESA (descubrimientos espaciales)
- [ ] arXiv (prepublicaciones destacadas)

### Futuro: Digitalización de Papers
- [ ] OCR de papers históricos Nobel
- [ ] Extracción de metadatos científicos
- [ ] Búsqueda semántica
- [ ] API REST pública

---

## 🤝 Contribuciones

Este proyecto acepta contribuciones en:
- Nuevas fuentes de datos
- Mejoras en análisis
- Visualizaciones
- Documentación

---

## 📄 Licencia y Datos

**Datos obtenidos de fuentes públicas**:
- **Wikidata**: CC0 (Dominio Público)
- **Nobel Prize API**: Datos abiertos
- **PubMed/NCBI**: Datos públicos de literatura médica
- **ThermoML/NIST-TRC**: Datos experimentales de publicaciones científicas revisadas por pares

**Código del proyecto**: Open Source

---

## 🚀 Quick Start

```bash
# 1. Instalar dependencias
pip install requests

# 2. Extraer todos los datos
python fetch_nobel_data.py
python fetch_scientific_discoveries.py
python fetch_medical_discoveries.py

# 3. Ejecutar análisis integrado
python analyze_discoveries.py

# 4. Explorar datasets generados
# - nobel_laureates_complete.json (660+ laureados)
# - discoveries_complete.json (1000+ descubrimientos)
# - medical_discoveries_complete.json (395+ artículos)
# - ThermoML.v2020-09-30/ (11,923 datasets termofísicos)
# - discoveries_analysis_report.json (análisis completo)
```

---

## 🌟 Reconocimientos

Agradecimientos a:
- **Nobel Prize Organization** por su API abierta
- **Wikidata** por su extensa base de datos científica
- **NCBI/PubMed** por facilitar acceso a literatura médica
- **NIST Thermodynamics Research Center** por ThermoML Database
- **IUPAC** por el estándar ThermoML
- Comunidad científica por compartir conocimiento abiertamente

---

**Proyecto**: Grandes Hitos de la Ciencia  
**Última actualización**: Diciembre 6, 2025  
**Versión**: 2.1 (Integración ThermoML)

---

**¡Explora los datos y descubre patrones en los grandes descubrimientos de la historia! 🔬🏆🌟🌡️**

**Fuentes de datos** (legacy):
    "total_laureates": 123
  },
  "statistics": {
    "total_laureates": 123,
    "by_gender": {
      "masculino": 110,
      "femenino": 13
    },
    "by_prize": {
      "Premio Nobel de Física": 45,
      "Premio Nobel de Química": 42,
      "Premio Nobel de Fisiología o Medicina": 36
    },
    "by_century": {
      "19": 50,
      "20": 73
    }
  },
  "laureates": [
    {
      "wikidata_id": "Q937",
      "name": "Albert Einstein",
      "gender": "masculino",
      "birth_date": "1879-03-14",
      "death_date": "1955-04-18",
      "demographics": {
        "birth_year": 1879,
        "death_year": 1955,
        "birth_decade": 1870,
        "birth_century": 19,
        "death_decade": 1950,
        "death_century": 20,
        "age_at_death": 76,
        "lived_decades": [1870, 1880, 1890, ...],
        "lived_centuries": [19, 20]
      },
      "birth_place": "Ulm",
      "birth_coords": {"lat": 48.4, "lon": 9.98},
      "residence_place": "Princeton",
      "death_place": "Princeton",
      "citizenship": "Estados Unidos",
      "field_of_work": "física teórica",
      "prizes": [
        {
          "prize": "Premio Nobel de Física",
          "year": "1921",
          "motivation": "por sus servicios a la física teórica..."
        }
      ]
    }
  ]
}
```

## Interoperabilidad

### Integración con otros proyectos

El módulo está diseñado para ser usado de forma independiente:

```python
import json

# Cargar datos
with open('PremiosNobel/nobel_laureates_complete.json', 'r', encoding='utf-8') as f:
    nobel_data = json.load(f)

# Filtrar por género
women = [l for l in nobel_data['laureates'] if l['gender'] == 'femenino']

# Filtrar por siglo
century_20 = [l for l in nobel_data['laureates'] 
              if l['demographics']['birth_century'] == 20]

# Obtener coordenadas para mapa
coords = [(l['name'], l['birth_coords']) 
          for l in nobel_data['laureates'] 
          if l['birth_coords']]
```

### Análisis Posibles

1. **Análisis Demográfico**
   - Distribución por género a lo largo del tiempo
   - Edad promedio al recibir el premio
   - Longevidad de los laureados

2. **Análisis Geográfico**
   - Mapa de lugares de nacimiento
   - Migración científica (nacimiento → residencia → muerte)
   - Concentraciones geográficas por época

3. **Análisis Temporal**
   - Evolución de premios por década
   - Tendencias en campos de investigación
   - Impacto de eventos históricos

4. **Análisis de Género**
   - Porcentaje de mujeres por premio
   - Evolución de participación femenina
   - Comparación entre disciplinas

## Campos Disponibles

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `wikidata_id` | string | ID de Wikidata (Q...) |
| `name` | string | Nombre completo |
| `gender` | string | masculino/femenino/desconocido |
| `birth_date` | string | Fecha ISO (YYYY-MM-DD) |
| `death_date` | string | Fecha ISO o null |
| `birth_place` | string | Nombre del lugar |
| `birth_coords` | object | {lat, lon} |
| `residence_place` | string | Lugar de residencia |
| `death_place` | string | Lugar de fallecimiento |
| `citizenship` | string | País de ciudadanía |
| `field_of_work` | string | Área de investigación |
| `demographics.birth_year` | number | Año de nacimiento |
| `demographics.birth_decade` | number | Década (1870, 1880...) |
| `demographics.birth_century` | number | Siglo (19, 20, 21) |
| `demographics.age_at_death` | number | Años vividos |
| `demographics.lived_decades` | array | [1870, 1880, ...] |
| `demographics.lived_centuries` | array | [19, 20] |
| `prizes` | array | Lista de premios |
| `prizes[].prize` | string | Tipo de premio |
| `prizes[].year` | string | Año del premio |
| `prizes[].motivation` | string | Razón del premio |

## Estadísticas Generadas

- Total de laureados
- Distribución por género (con porcentajes)
- Distribución por tipo de premio
- Distribución por siglo de nacimiento
- Distribución por década de nacimiento
- Laureados con datos completos
- Laureado más longevo
- Laureado fallecido más joven

## Próximas Mejoras

- [ ] Agregar datos de afiliaciones institucionales
- [ ] Incluir colaboradores y co-ganadores
- [ ] Relacionar con elementos químicos descubiertos
- [ ] Visualización interactiva de datos
- [ ] API REST para consultas
- [ ] Exportación a formatos CSV, Excel
- [ ] Análisis de redes de colaboración
- [ ] Timeline interactivo

## Licencia

Datos obtenidos de fuentes públicas:
- Wikidata: CC0 1.0
- Nobel Prize API: Datos abiertos

## Autor

Módulo creado para análisis científico e histórico de Premios Nobel.
