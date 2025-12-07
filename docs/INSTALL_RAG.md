# Guía de Instalación - Sistema RAG
## Grandes Hitos de la Ciencia - Hybrid GraphRAG

Esta guía cubre la instalación completa del sistema RAG (Retrieval-Augmented Generation) para VS Code.

---

## 📋 Requisitos Previos

### Software Requerido

- **Python** 3.8 o superior
  - Verificar: `python --version`
  - Descargar: https://www.python.org/downloads/

- **Node.js** 14.x o superior (para extensión VS Code)
  - Verificar: `node --version`
  - Descargar: https://nodejs.org/

- **Visual Studio Code** 1.85.0 o superior
  - Verificar: `code --version`
  - Descargar: https://code.visualstudio.com/

- **Git** (opcional, para clonar repositorio)
  - Verificar: `git --version`
  - Descargar: https://git-scm.com/

### Recursos del Sistema

- **RAM**: Mínimo 8GB (recomendado 16GB)
- **Espacio en disco**: ~5GB
  - Datasets: ~500MB
  - Índices RAG: ~2GB
  - Dependencies: ~1GB
  - VS Code Extension: ~50MB

---

## 🚀 Instalación Paso a Paso

### Paso 1: Clonar o Descargar Proyecto

**Opción A: Con Git**
```powershell
git clone https://github.com/grandes-hitos/proyecto.git
cd "Grandes hitos de la ciencia"
```

**Opción B: Descarga ZIP**
1. Descargar ZIP desde GitHub
2. Extraer a `C:\Users\<usuario>\.vscode\Grandes hitos de la ciencia`
3. Abrir en VS Code

---

### Paso 2: Configurar Entorno Python

#### 2.1 Crear Entorno Virtual (Recomendado)

**Windows (PowerShell)**:
```powershell
# Crear entorno virtual
python -m venv venv

# Activar
.\venv\Scripts\Activate.ps1

# Si hay error de permisos:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**Linux/macOS**:
```bash
# Crear entorno virtual
python3 -m venv venv

# Activar
source venv/bin/activate
```

#### 2.2 Instalar Dependencias Python

```powershell
# Con entorno virtual activado
pip install --upgrade pip
pip install -r requirements-rag.txt
```

**Verificar instalación**:
```powershell
python -c "import llama_index; import chromadb; import langchain; print('✅ Dependencias OK')"
```

**Dependencias principales instaladas**:
- `llama-index` 0.10+ - Framework RAG
- `langchain` 0.1+ - Workflow orchestration
- `chromadb` 0.4.22+ - Vector database
- `sentence-transformers` 2.3+ - Embeddings
- `pandas`, `numpy`, `networkx` - Data processing

---

### Paso 3: Construir Índices RAG

#### 3.1 Construir Grafo de Conocimiento

```powershell
python graph_builder.py
```

**Salida esperada**:
```
🔨 Construyendo grafo de conocimiento...
📄 Cargando datos...
  → Nobel laureates: 660 registros
  → Discoveries: 1000 registros
  → Medical articles: 395 registros
  → Elements: 118 registros

🏗️ Construyendo nodos...
  ✓ 2500 nodos creados

🔗 Construyendo aristas...
  ✓ 5800 aristas creadas

💾 Guardando grafo...
  ✓ Grafo guardado en: data/rag/indexes/knowledge_graph.json

✅ Grafo de conocimiento construido exitosamente
```

**Tiempo estimado**: 2-3 minutos

#### 3.2 Construir Índice Vectorial

```powershell
python vector_indexer.py
```

**Salida esperada**:
```
🔨 Construyendo índice vectorial...
📄 Procesando documentos...
  → Procesando nobel: nobel_laureates_complete.json
    ✓ 660 chunks creados
  → Procesando discoveries: discoveries_complete.json
    ✓ 1000 chunks creados
  → Procesando medical: medical_discoveries_complete.json
    ✓ 395 chunks creados
  → Procesando Markdown: README.md
    ✓ 15 chunks creados

  ✓ Total chunks procesados: 3200

🔮 Creando índice vectorial...
  → Indexando 3200 documentos...
  [████████████████████] 100%
  ✓ Índice guardado en: data/rag/indexes/

✅ Índice vectorial construido exitosamente

📊 Resumen:
  Total chunks: 3200
  Modelo embeddings: sentence-transformers/all-MiniLM-L6-v2
  Vector DB: chromadb
```

**Tiempo estimado**: 10-15 minutos (depende de CPU)

**Nota**: La primera ejecución descargará el modelo de embeddings (~100MB).

---

### Paso 4: Instalar VS Code Extension

#### 4.1 Navegar a Directorio de Extensión

```powershell
cd .vscode-extension
```

#### 4.2 Instalar Dependencias Node.js

```powershell
npm install
```

**Verificar `node_modules/`**:
```powershell
ls node_modules
# Debe mostrar: vscode, typescript, eslint, etc.
```

#### 4.3 Compilar TypeScript

```powershell
npm run compile
```

**Salida esperada**:
```
> grandes-hitos-ciencia@1.0.0 compile
> tsc -p ./

✨ Compilación exitosa
```

**Verificar carpeta `out/`**:
```powershell
ls out
# Debe mostrar: extension.js, extension.js.map
```

#### 4.4 Empaquetar Extensión (Opcional)

**Instalar VSCE**:
```powershell
npm install -g @vscode/vsce
```

**Crear VSIX**:
```powershell
vsce package
```

**Salida**:
```
grandes-hitos-ciencia-1.0.0.vsix creado exitosamente
```

#### 4.5 Instalar en VS Code

**Opción A: Desde VSIX**
```powershell
code --install-extension grandes-hitos-ciencia-1.0.0.vsix
```

**Opción B: Desde VS Code UI**
1. Abrir VS Code
2. `Ctrl+Shift+P` → "Extensions: Install from VSIX"
3. Seleccionar `grandes-hitos-ciencia-1.0.0.vsix`

**Opción C: Development Mode** (para desarrollo)
```powershell
# Abrir folder de extensión en VS Code
code .

# Presionar F5 para lanzar Extension Development Host
```

---

### Paso 5: Configurar Extensión

#### 5.1 Abrir Configuración VS Code

`Ctrl+,` (o `Cmd+,` en macOS) → Buscar "Grandes Hitos"

#### 5.2 Configurar Python Path

**Encontrar Python Path**:
```powershell
# Windows
(Get-Command python).Source

# Linux/macOS
which python3
```

**Configurar en VS Code**:
```json
{
  "grandesHitos.pythonPath": "C:\\Users\\<usuario>\\.vscode\\Grandes hitos de la ciencia\\venv\\Scripts\\python.exe"
}
```

#### 5.3 Ajustar Parámetros RAG (Opcional)

```json
{
  "grandesHitos.ragMode": "hybrid",      // "vector" | "graph" | "hybrid"
  "grandesHitos.vectorWeight": 0.6,      // 0.0 - 1.0
  "grandesHitos.graphWeight": 0.4,       // 0.0 - 1.0
  "grandesHitos.topK": 5                 // 1 - 20
}
```

---

## ✅ Verificación de Instalación

### Test 1: CLI Query Engine

```powershell
# Volver al directorio raíz
cd ..

# Ejecutar query de prueba
python query_cli.py --query "Marie Curie" --mode hybrid --top-k 3
```

**Salida esperada**:
```
🔧 Inicializando sistema RAG...
✅ Query Engine inicializado

🔍 Consultando: 'Marie Curie'
   Modo: hybrid | Top-K: 3

🔍 Consulta: Marie Curie
📊 Total resultados: 3

--- Resultado 1 (Score: 0.892) ---
Fuente: nobel_laureates_complete.json
Modo: vector

Contenido:
Laureado Nobel: Marie Curie
Campo: Física/Química
...
```

### Test 2: VS Code Chat Participant

1. Abrir VS Code
2. Abrir Chat Panel: `Ctrl+Alt+I` (o `Cmd+Alt+I` en macOS)
3. Escribir: `@ciencia ¿Quién fue Marie Curie?`
4. Verificar respuesta con resultados de búsqueda

**Respuesta esperada**:
```
🔍 Resultados para: "¿Quién fue Marie Curie?"

Encontrados 3 resultados relevantes.

Resultado 1 (Score: 0.892)
Fuente: nobel_laureates_complete.json | Modo: vector
...
```

### Test 3: Slash Commands

```
@ciencia /nobel_analysis física
@ciencia /discovery_timeline vacunas
@ciencia /graph_explore Marie Curie
```

---

## 🐛 Troubleshooting

### Problema 1: Error al importar LlamaIndex

**Síntoma**:
```
ImportError: No module named 'llama_index'
```

**Solución**:
```powershell
# Verificar entorno virtual activado
# Reinstalar dependencias
pip install --upgrade llama-index
```

### Problema 2: ChromaDB no encuentra índices

**Síntoma**:
```
CollectionNotFound: Collection 'grandes_hitos_ciencia' not found
```

**Solución**:
```powershell
# Reconstruir índice vectorial
python vector_indexer.py
```

### Problema 3: Extension no aparece en VS Code

**Síntoma**: `@ciencia` no autocompleta en Chat

**Solución**:
1. Verificar instalación:
   ```powershell
   code --list-extensions | Select-String "grandes-hitos"
   ```

2. Si no aparece, reinstalar:
   ```powershell
   code --install-extension grandes-hitos-ciencia-1.0.0.vsix --force
   ```

3. Recargar VS Code: `Ctrl+Shift+P` → "Developer: Reload Window"

### Problema 4: Python subprocess timeout

**Síntoma**: Extensión cuelga esperando respuesta

**Solución**:
1. Verificar Python path en configuración
2. Probar query manualmente:
   ```powershell
   python query_cli.py --query "test" --json
   ```
3. Aumentar timeout en `extension.ts` (si desarrollas)

### Problema 5: Memoria insuficiente

**Síntoma**: Error `MemoryError` durante indexación

**Solución**:
```powershell
# Indexar en lotes más pequeños
# Editar vector_indexer.py:
# - Reducir chunk_size de 512 a 256
# - Limitar datasets procesados (comentar algunos)
```

---

## 🔧 Configuración Avanzada

### Usar GPU para Embeddings (Opcional)

**Requisitos**: CUDA 11.8+, GPU NVIDIA

```powershell
# Instalar PyTorch con CUDA
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Modificar vector_indexer.py:
# embed_model = HuggingFaceEmbedding(
#     model_name="sentence-transformers/all-MiniLM-L6-v2",
#     device="cuda"  # ← Agregar esto
# )
```

**Speedup esperado**: 3-5x más rápido

### Configurar Logging

**Crear archivo `logging.conf`**:
```ini
[loggers]
keys=root,rag

[handlers]
keys=consoleHandler,fileHandler

[formatters]
keys=simpleFormatter

[logger_root]
level=INFO
handlers=consoleHandler

[logger_rag]
level=DEBUG
handlers=fileHandler
qualname=rag

[handler_consoleHandler]
class=StreamHandler
level=INFO
formatter=simpleFormatter
args=(sys.stdout,)

[handler_fileHandler]
class=FileHandler
level=DEBUG
formatter=simpleFormatter
args=('rag.log', 'a')

[formatter_simpleFormatter]
format=%(asctime)s - %(name)s - %(levelname)s - %(message)s
```

**Usar en scripts**:
```python
import logging.config
logging.config.fileConfig('logging.conf')
```

---

## 🔄 Actualización de Índices

### Manual

```powershell
# Reconstruir todo
python graph_builder.py
python vector_indexer.py
```

### Automático (CI/CD)

El workflow de GitHub Actions (`.github/workflows/rag_update.yml`) ejecuta automáticamente:
- Cada push a `main`
- Cada domingo a las 00:00 UTC
- Manualmente desde Actions tab

**Ver estado**:
```
https://github.com/<usuario>/<repo>/actions
```

---

## 📊 Validación de Instalación

**Script de validación completo**:
```powershell
# Crear test_installation.py
python -c "
import sys
print('🔍 Validando instalación...')

# Test 1: Imports
try:
    import llama_index
    import chromadb
    import langchain
    print('✅ Dependencias Python OK')
except ImportError as e:
    print(f'❌ Error importando: {e}')
    sys.exit(1)

# Test 2: Índices
from pathlib import Path
graph_file = Path('data/rag/indexes/knowledge_graph.json')
chroma_dir = Path('data/rag/indexes/chroma_db')

if graph_file.exists():
    print(f'✅ Grafo de conocimiento: {graph_file}')
else:
    print('❌ Grafo no encontrado')

if chroma_dir.exists():
    print(f'✅ ChromaDB: {chroma_dir}')
else:
    print('❌ ChromaDB no encontrado')

# Test 3: Query Engine
try:
    from rag_setup import initialize_rag_system
    config, loader = initialize_rag_system()
    print('✅ Sistema RAG inicializado')
except Exception as e:
    print(f'❌ Error inicializando RAG: {e}')
    sys.exit(1)

print('\n🎉 ¡Instalación completa y funcional!')
"
```

---

## 🆘 Soporte

- **Issues**: https://github.com/grandes-hitos/proyecto/issues
- **Documentación**: [RAG_ARCHITECTURE.md](RAG_ARCHITECTURE.md)
- **Email**: soporte@grandes-hitos.com

---

**Versión**: 1.0  
**Última actualización**: 6 de diciembre de 2025
