# Flujo de Integración ThermoML → DWSIM

## Diagrama de Flujo

```
┌─────────────────────────────────────────────────────────────────┐
│                   GRANDES HITOS DE LA CIENCIA                   │
│              Integración ThermoML → DWSIM Industrial             │
│                                                                   │
│  Autor: Roberto Andrés Flores Núñez                              │
│  Email: roberto.flores.n1987@gmail.com                           │
└─────────────────────────────────────────────────────────────────┘

                              ┌──────────┐
                              │  INICIO  │
                              └────┬─────┘
                                   │
                                   ▼
┌──────────────────────────────────────────────────────────────────┐
│ FASE 1: EXTRACCIÓN DE DATOS                                      │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────────┐       ┌─────────────────┐                  │
│  │  ThermoML DB    │       │ Premios Nobel   │                  │
│  │  (11,923 files) │       │ (660+ laureados)│                  │
│  └────────┬────────┘       └────────┬────────┘                  │
│           │                         │                            │
│           ▼                         ▼                            │
│  ┌─────────────────┐       ┌─────────────────┐                  │
│  │ JSON Datasets   │       │nobel_elements   │                  │
│  │ 10.1007/        │       │     .json       │                  │
│  │ 10.1016/        │       └────────┬────────┘                  │
│  │ 10.1021/        │                │                            │
│  └────────┬────────┘                │                            │
│           │                         │                            │
│           └──────────┬──────────────┘                            │
│                      ▼                                            │
│           ┌──────────────────────┐                               │
│           │  ThermoMLExtractor   │                               │
│           │  • scan_datasets()   │                               │
│           │  • extract_from_json()│                              │
│           │  • relate_to_nobel() │                               │
│           └──────────┬───────────┘                               │
└──────────────────────┼───────────────────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────────────────┐
│ FASE 2: PROCESAMIENTO Y ESTRUCTURACIÓN                          │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────────────────────────────────┐               │
│  │  Compound Objects (Compuestos Químicos)       │               │
│  ├──────────────────────────────────────────────┤               │
│  │  • name: String                               │               │
│  │  • formula: String                            │               │
│  │  • cas_number: String                         │               │
│  │  • properties: List[ThermoMLProperty]         │               │
│  │  • nobel_relation: Dict (opcional)            │               │
│  └──────────────────┬───────────────────────────┘               │
│                     │                                             │
│                     ▼                                             │
│  ┌──────────────────────────────────────────────┐               │
│  │  ThermoMLProperty Objects                     │               │
│  ├──────────────────────────────────────────────┤               │
│  │  • property_name: String                      │               │
│  │  • value: Float                               │               │
│  │  • unit: String                               │               │
│  │  • temperature: Float (K)                     │               │
│  │  • pressure: Float (Pa)                       │               │
│  │  • uncertainty: Float                         │               │
│  │  • source_doi: String                         │               │
│  └──────────────────┬───────────────────────────┘               │
└────────────────────┼─────────────────────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────────────────────┐
│ FASE 3: EXPORTACIÓN A DWSIM                                      │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────┐                                            │
│  │  DWSIMExporter   │                                            │
│  └────────┬─────────┘                                            │
│           │                                                       │
│           ├──────────────┬──────────────┬──────────────┐        │
│           ▼              ▼              ▼              ▼        │
│  ┌──────────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐  │
│  │ JSON Format  │ │XML Format│ │MD Report │ │ Statistics   │  │
│  │              │ │          │ │          │ │              │  │
│  │ DWSIM        │ │ DWSIM    │ │ Human    │ │ Analytics    │  │
│  │ Compatible   │ │Compatible│ │ Readable │ │              │  │
│  └──────┬───────┘ └────┬─────┘ └────┬─────┘ └──────┬───────┘  │
└─────────┼──────────────┼────────────┼───────────────┼───────────┘
          │              │            │               │
          └──────────────┴────────────┴───────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────────────┐
│ FASE 4: INTEGRACIÓN CON DWSIM                                    │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌────────────────────────────────────────────────┐             │
│  │  DWSIM Simulator (Industrial)                  │             │
│  ├────────────────────────────────────────────────┤             │
│  │                                                 │             │
│  │  1. Cargar datos exportados:                   │             │
│  │     • thermoml_compounds.json                  │             │
│  │     • thermoml_compounds.xml                   │             │
│  │                                                 │             │
│  │  2. Configurar simulación:                     │             │
│  │     • Seleccionar compuestos                   │             │
│  │     • Definir condiciones operación            │             │
│  │     • Configurar equipos                       │             │
│  │                                                 │             │
│  │  3. Ejecutar simulación:                       │             │
│  │     • Cálculos termodinámicos                  │             │
│  │     • Balance de masa/energía                  │             │
│  │     • Optimización de proceso                  │             │
│  │                                                 │             │
│  │  4. Resultados:                                │             │
│  │     • Reportes de proceso                      │             │
│  │     • Diagramas de flujo                       │             │
│  │     • Análisis de sensibilidad                 │             │
│  └────────────────┬───────────────────────────────┘             │
└───────────────────┼───────────────────────────────────────────────┘
                    │
                    ▼
┌──────────────────────────────────────────────────────────────────┐
│ FASE 5: ANÁLISIS Y VISUALIZACIÓN                                │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────────┐│
│  │ Histórico Nobel │  │   Propiedades   │  │   Simulación     ││
│  │                 │  │   Termofísicas  │  │   Industrial     ││
│  │ • Descubridor   │  │                 │  │                  ││
│  │ • Año premio    │──│ • Densidad      │──│ • Optimización   ││
│  │ • Motivación    │  │ • Viscosidad    │  │ • Diseño proceso ││
│  │                 │  │ • Entalpía      │  │ • Análisis costo ││
│  └─────────────────┘  └─────────────────┘  └──────────────────┘│
│                                ▼                                  │
│                   ┌────────────────────────┐                     │
│                   │  Dashboard Integrado   │                     │
│                   │  • Historia ciencia    │                     │
│                   │  • Datos experimentales│                     │
│                   │  • Simulación industrial                     │
│                   └────────────────────────┘                     │
└──────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                         ┌─────────┐
                         │   FIN   │
                         └─────────┘
```

## Componentes del Flujo

### 1. Entrada de Datos

| Fuente | Cantidad | Formato | Descripción |
|--------|----------|---------|-------------|
| ThermoML 10.1007 | ~200 | JSON/XML | Springer journals |
| ThermoML 10.1016 | ~350 | JSON/XML | Elsevier journals |
| ThermoML 10.1021 | ~450 | JSON/XML | ACS journals |
| Nobel Elements | 118 | JSON | Elementos + Premios Nobel |

### 2. Procesamiento

```python
# Pipeline de procesamiento
ThermoMLExtractor → Compound Objects → DWSIMExporter → DWSIM Files
```

### 3. Salida DWSIM

| Archivo | Formato | Uso |
|---------|---------|-----|
| `thermoml_compounds.json` | JSON | Importar a DWSIM |
| `thermoml_compounds.xml` | XML | Importar a DWSIM |
| `integration_report.md` | Markdown | Documentación |

---

## Ejecución del Flujo

### Paso 1: Preparación

```bash
# Verificar que existen los datos
ls ThermoML.v2020-09-30/
ls nobel_elements.json
```

### Paso 2: Ejecutar Script

```bash
# Activar entorno virtual (si existe)
.venv\Scripts\Activate.ps1

# Ejecutar flujo completo
python thermoml_to_dwsim.py
```

### Paso 3: Verificar Salida

```bash
# Ver archivos generados
ls dwsim_integration/

# Leer reporte
cat dwsim_integration/integration_report.md
```

### Paso 4: Importar a DWSIM

1. Abrir DWSIM
2. Tools → Python Script Manager
3. Cargar `thermoml_compounds.json`
4. Configurar simulación
5. Ejecutar

---

## Métricas del Flujo

### Performance Esperado

- **Tiempo de ejecución**: ~5-10 minutos
- **Memoria requerida**: ~500 MB
- **Archivos generados**: 3
- **Compuestos procesados**: ~500-1000
- **Propiedades extraídas**: ~5000-10000

### Validación

```python
# Validar salida
import json

with open('dwsim_integration/thermoml_compounds.json', 'r') as f:
    data = json.load(f)
    
print(f"Total compuestos: {len(data['compounds'])}")
print(f"Metadata: {data['metadata']}")
```

---

## Casos de Uso

### 1. Diseño de Proceso Industrial

- Seleccionar compuestos con datos Nobel
- Simular proceso con propiedades ThermoML
- Optimizar condiciones operación

### 2. Investigación Histórica

- Analizar evolución de datos termofísicos
- Relacionar descubrimientos Nobel con aplicaciones
- Visualizar impacto científico

### 3. Educación en Ingeniería

- Combinar historia de la ciencia con práctica
- Simular procesos basados en descubrimientos históricos
- Aprender con datos experimentales reales

---

**Autor**: Roberto Andrés Flores Núñez  
**Email**: roberto.flores.n1987@gmail.com  
**Proyecto**: Grandes Hitos de la Ciencia  
**Versión**: 1.0  
**Fecha**: Diciembre 6, 2025
