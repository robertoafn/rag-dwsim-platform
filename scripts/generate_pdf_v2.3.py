#!/usr/bin/env python3
"""
Generador de PDF v2.3 - Grandes Hitos de la Ciencia + DWSIM
============================================================
Genera un PDF consolidado del proyecto para documentación y análisis.

Autor: Roberto Andrés Flores Núñez
Fecha: Diciembre 2025
"""

import os
import json
from datetime import datetime
from pathlib import Path

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch, cm
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
    from reportlab.lib import colors
except ImportError:
    print("⚠️ Instalando reportlab...")
    import subprocess
    import sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "reportlab"])
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch, cm
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
    from reportlab.lib import colors

VERSION = "2.3"
PROJECT_NAME = "Grandes Hitos de la Ciencia + DWSIM"
DATE_STR = datetime.now().strftime("%Y%m%d")
OUTPUT_FILE = f"Grandes_Hitos_de_la_Ciencia_v{VERSION}_{DATE_STR}.pdf"

def load_project_stats():
    """Cargar estadísticas del proyecto desde archivos JSON"""
    stats = {
        "thermoml": 0,
        "materials": 0,
        "oqmd": 0,
        "elements": 0,
        "nobel": 0,
        "discoveries": 0,
        "measurements": 0,
        "property_types": 0
    }
    
    # ThermoML
    thermoml_path = Path("dwsim_integration/thermoml_compounds_full.json")
    if thermoml_path.exists():
        with open(thermoml_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            stats["thermoml"] = len(data.get("compounds", []))
            stats["measurements"] = sum(c.get("n_sources", 0) for c in data.get("compounds", []))
            stats["property_types"] = len(set(
                p for c in data.get("compounds", [])
                for p in c.get("properties", [])
            ))
    
    # Materials Project
    mp_path = Path("materials_project/materials_database.json")
    if mp_path.exists():
        with open(mp_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            stats["materials"] = len(data.get("materials", []))
    
    # OQMD
    oqmd_path = Path("oqmd/oqmd_database.json")
    if oqmd_path.exists():
        with open(oqmd_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            stats["oqmd"] = len(data.get("materials", []))
    
    # Elements
    elem_path = Path("nobel_elements.json")
    if elem_path.exists():
        with open(elem_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, list):
                stats["elements"] = len(data)
            else:
                stats["elements"] = len(data.get("elements", []))
    
    return stats

def load_case_study():
    """Cargar caso de estudio ROI"""
    cs_path = Path("reports/roi_case_study.json")
    if cs_path.exists():
        with open(cs_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def load_rag_comparison():
    """Cargar comparación RAG"""
    rag_path = Path("reports/rag_comparison_report.json")
    if rag_path.exists():
        with open(rag_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def read_markdown_file(filepath):
    """Leer archivo markdown y limpiar para PDF"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        # Limpiar caracteres problemáticos para reportlab
        content = content.replace('•', '-')
        content = content.replace('→', '->')
        content = content.replace('←', '<-')
        content = content.replace('✅', '[OK]')
        content = content.replace('❌', '[X]')
        content = content.replace('⚠️', '[!]')
        content = content.replace('📊', '[DATA]')
        content = content.replace('🔬', '[SCI]')
        content = content.replace('⚗️', '[CHEM]')
        content = content.replace('🧠', '[AI]')
        content = content.replace('💰', '[$]')
        content = content.replace('📈', '[CHART]')
        content = content.replace('🎯', '[TARGET]')
        return content
    except Exception as e:
        return f"Error loading {filepath}: {e}"

def create_styles():
    """Crear estilos personalizados para el PDF"""
    styles = getSampleStyleSheet()
    
    # Título principal
    styles.add(ParagraphStyle(
        name='MainTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#1e90ff')
    ))
    
    # Subtítulo
    styles.add(ParagraphStyle(
        name='SubTitle',
        parent=styles['Heading2'],
        fontSize=14,
        spaceAfter=20,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#6e7681')
    ))
    
    # Sección
    styles.add(ParagraphStyle(
        name='SectionTitle',
        parent=styles['Heading2'],
        fontSize=16,
        spaceBefore=20,
        spaceAfter=12,
        textColor=colors.HexColor('#00d4ff')
    ))
    
    # Subsección
    styles.add(ParagraphStyle(
        name='SubSection',
        parent=styles['Heading3'],
        fontSize=12,
        spaceBefore=12,
        spaceAfter=8,
        textColor=colors.HexColor('#4a9eff')
    ))
    
    # Texto normal - usar estilo existente modificado
    styles['BodyText'].fontSize = 10
    styles['BodyText'].leading = 14
    styles['BodyText'].alignment = TA_JUSTIFY
    
    # Código - modificar existente o crear con nombre diferente
    if 'Code' in [s.name for s in styles.byName.values()]:
        styles['Code'].fontName = 'Courier'
        styles['Code'].fontSize = 8
        styles['Code'].leading = 10
        styles['Code'].leftIndent = 20
        styles['Code'].textColor = colors.HexColor('#87ceeb')
    else:
        styles.add(ParagraphStyle(
            name='Code',
            parent=styles['Normal'],
            fontName='Courier',
            fontSize=8,
            leading=10,
            leftIndent=20,
            textColor=colors.HexColor('#87ceeb')
        ))
    
    # Estadística
    styles.add(ParagraphStyle(
        name='StatStyle',
        parent=styles['Normal'],
        fontSize=11,
        leading=16,
        leftIndent=30
    ))
    
    return styles

def generate_pdf():
    """Generar el PDF completo del proyecto"""
    print(f"\n{'='*60}")
    print(f"  Generando PDF: {OUTPUT_FILE}")
    print(f"{'='*60}\n")
    
    # Cargar datos
    print("📊 Cargando estadísticas del proyecto...")
    stats = load_project_stats()
    case_study = load_case_study()
    rag_report = load_rag_comparison()
    
    total_entities = (
        stats["thermoml"] + stats["materials"] + stats["oqmd"] + stats["elements"]
    )
    
    print(f"  - ThermoML: {stats['thermoml']:,} compuestos")
    print(f"  - Materials Project: {stats['materials']:,} materiales")
    print(f"  - OQMD: {stats['oqmd']:,} materiales")
    print(f"  - Elementos: {stats['elements']}")
    print(f"  - TOTAL: {total_entities:,}")
    
    # Crear documento
    doc = SimpleDocTemplate(
        OUTPUT_FILE,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )
    
    styles = create_styles()
    story = []
    
    # ========== PORTADA ==========
    story.append(Spacer(1, 2*inch))
    story.append(Paragraph(PROJECT_NAME, styles['MainTitle']))
    story.append(Paragraph("Plataforma de Simulacion Industrial con RAG Semantico", styles['SubTitle']))
    story.append(Spacer(1, 0.5*inch))
    story.append(Paragraph(f"Version {VERSION}", styles['SubTitle']))
    story.append(Paragraph(datetime.now().strftime("%d de %B de %Y"), styles['SubTitle']))
    story.append(Spacer(1, 1*inch))
    
    # Estadísticas en portada
    stats_data = [
        ['Fuente de Datos', 'Cantidad'],
        ['ThermoML (NIST-TRC)', f'{stats["thermoml"]:,} compuestos'],
        ['Materials Project', f'{stats["materials"]:,} materiales'],
        ['OQMD', f'{stats["oqmd"]:,} materiales DFT'],
        ['Elementos Quimicos', f'{stats["elements"]} elementos'],
        ['Mediciones Experimentales', f'{stats["measurements"]:,}'],
        ['TOTAL ENTIDADES', f'{total_entities:,}'],
    ]
    
    stats_table = Table(stats_data, colWidths=[3*inch, 2*inch])
    stats_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e90ff')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#00d4ff')),
        ('TEXTCOLOR', (0, -1), (-1, -1), colors.black),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#21262d')),
    ]))
    story.append(stats_table)
    
    story.append(Spacer(1, 1*inch))
    story.append(Paragraph("Autor: Roberto Andres Flores Nunez", styles['BodyText']))
    story.append(Paragraph("Email: roberto.flores.n1987@gmail.com", styles['BodyText']))
    
    story.append(PageBreak())
    
    # ========== TABLA DE CONTENIDOS ==========
    story.append(Paragraph("Tabla de Contenidos", styles['SectionTitle']))
    story.append(Spacer(1, 0.3*inch))
    
    toc_items = [
        "1. Resumen Ejecutivo",
        "2. Arquitectura del Sistema",
        "3. Fuentes de Datos",
        "   3.1 ThermoML (NIST-TRC)",
        "   3.2 Materials Project",
        "   3.3 OQMD",
        "4. Sistema RAG",
        "   4.1 Busqueda Vectorial",
        "   4.2 Grafo de Conocimiento",
        "   4.3 Busqueda Hibrida",
        "5. Integracion DWSIM",
        "   5.1 Property Packages",
        "   5.2 Flujo de Trabajo",
        "6. Caso de Estudio",
        "   6.1 Destilacion Etanol-Agua",
        "   6.2 Resultados Simulados vs Experimentales",
        "   6.3 Valor Agregado para el Ingeniero",
        "7. Comparacion RAG vs Busqueda Simple",
        "8. Conclusiones",
        "9. Anexos",
    ]
    
    for item in toc_items:
        story.append(Paragraph(item, styles['BodyText']))
    
    story.append(PageBreak())
    
    # ========== 1. RESUMEN EJECUTIVO ==========
    story.append(Paragraph("1. Resumen Ejecutivo", styles['SectionTitle']))
    story.append(Spacer(1, 0.2*inch))
    
    resumen = f"""
    Este proyecto integra multiples fuentes de datos cientificos con el simulador 
    de procesos quimicos DWSIM, utilizando un sistema de Recuperacion Aumentada 
    por Generacion (RAG) para facilitar el acceso a datos termofisicos validados.
    
    La plataforma proporciona acceso a {total_entities:,} entidades cientificas, 
    incluyendo {stats['thermoml']:,} compuestos del ThermoML NIST-TRC con 
    {stats['measurements']:,} mediciones experimentales, {stats['materials']:,} 
    materiales del Materials Project, y {stats['oqmd']:,} materiales con calculos 
    DFT del OQMD.
    
    El sistema RAG hibrido combina busqueda vectorial semantica con un grafo de 
    conocimiento, logrando una mejora promedio del +61.4% en precision de busqueda 
    comparado con metodos tradicionales.
    """
    story.append(Paragraph(resumen.replace('\n', ' ').strip(), styles['BodyText']))
    
    story.append(PageBreak())
    
    # ========== 2. ARQUITECTURA ==========
    story.append(Paragraph("2. Arquitectura del Sistema", styles['SectionTitle']))
    story.append(Spacer(1, 0.2*inch))
    
    arquitectura = """
    La arquitectura del sistema se compone de cuatro capas principales:
    
    CAPA 1 - FUENTES DE DATOS:
    - ThermoML XML (NIST-TRC): Datos experimentales validados
    - Materials Project API: Propiedades de materiales computadas
    - OQMD API: Calculos DFT de materiales
    - Elementos periodicos con propiedades extendidas
    
    CAPA 2 - PROCESAMIENTO:
    - Parser ThermoML para extraccion de propiedades
    - Normalizacion y validacion de datos
    - Indexacion vectorial con embeddings
    - Construccion de grafo de conocimiento
    
    CAPA 3 - SISTEMA RAG:
    - Indice vectorial ChromaDB
    - Grafo de conocimiento JSON
    - Motor de busqueda hibrida
    - Expansion semantica de queries
    
    CAPA 4 - INTEGRACION DWSIM:
    - Conector DWSIM Python
    - Property Packages (NRTL, UNIQUAC, Peng-Robinson, etc.)
    - Importacion automatica de propiedades
    - Validacion contra datos experimentales
    """
    
    for line in arquitectura.strip().split('\n'):
        if line.strip():
            story.append(Paragraph(line.strip(), styles['BodyText']))
            story.append(Spacer(1, 4))
    
    story.append(PageBreak())
    
    # ========== 3. FUENTES DE DATOS ==========
    story.append(Paragraph("3. Fuentes de Datos", styles['SectionTitle']))
    
    # 3.1 ThermoML
    story.append(Paragraph("3.1 ThermoML (NIST-TRC)", styles['SubSection']))
    thermoml_text = f"""
    ThermoML es un estandar XML desarrollado por NIST-TRC (National Institute of 
    Standards and Technology - Thermodynamics Research Center) para el intercambio 
    de datos termofisicos experimentales.
    
    Estadisticas de la base de datos:
    - Compuestos: {stats['thermoml']:,}
    - Tipos de propiedades: {stats['property_types']}
    - Mediciones experimentales: {stats['measurements']:,}
    - Fuentes: Publicaciones cientificas con DOI
    
    Propiedades disponibles incluyen: densidad, viscosidad, presion de vapor, 
    capacidad calorifica, conductividad termica, entalpias de vaporizacion, 
    coeficientes de actividad, y datos de equilibrio de fases.
    """
    story.append(Paragraph(thermoml_text.replace('\n', ' ').strip(), styles['BodyText']))
    
    # 3.2 Materials Project
    story.append(Paragraph("3.2 Materials Project", styles['SubSection']))
    mp_text = f"""
    Materials Project es una iniciativa del DOE que proporciona propiedades de 
    materiales calculadas mediante DFT (Density Functional Theory).
    
    Estadisticas:
    - Materiales: {stats['materials']:,}
    - Propiedades: Energia de formacion, band gap, densidad, estructura cristalina
    - Metodo: Calculos DFT con VASP
    """
    story.append(Paragraph(mp_text.replace('\n', ' ').strip(), styles['BodyText']))
    
    # 3.3 OQMD
    story.append(Paragraph("3.3 OQMD (Open Quantum Materials Database)", styles['SubSection']))
    oqmd_text = f"""
    OQMD es una base de datos abierta de propiedades de materiales calculadas 
    mediante primeros principios.
    
    Estadisticas:
    - Materiales: {stats['oqmd']:,}
    - Propiedades: Energia de formacion, volumen, estabilidad
    - Metodo: Calculos DFT
    """
    story.append(Paragraph(oqmd_text.replace('\n', ' ').strip(), styles['BodyText']))
    
    story.append(PageBreak())
    
    # ========== 4. SISTEMA RAG ==========
    story.append(Paragraph("4. Sistema RAG (Retrieval-Augmented Generation)", styles['SectionTitle']))
    
    rag_text = """
    El sistema RAG implementa una arquitectura hibrida que combina tres metodos 
    de recuperacion de informacion:
    
    BUSQUEDA VECTORIAL:
    Utiliza embeddings semanticos para encontrar documentos similares basandose 
    en el significado del texto, no solo en palabras clave. Implementado con 
    ChromaDB como vector store.
    
    GRAFO DE CONOCIMIENTO:
    Representa relaciones entre entidades (compuestos, propiedades, fuentes) 
    permitiendo navegacion contextual y descubrimiento de conexiones.
    
    BUSQUEDA HIBRIDA:
    Combina resultados de ambos metodos con ponderacion adaptativa, aplicando 
    expansion semantica de queries para mejorar recall.
    """
    story.append(Paragraph(rag_text.replace('\n', ' ').strip(), styles['BodyText']))
    
    # Resultados RAG
    if rag_report:
        story.append(Spacer(1, 0.3*inch))
        story.append(Paragraph("Resultados de Comparacion RAG vs Simple:", styles['SubSection']))
        
        summary = rag_report.get("summary", {})
        rag_stats = [
            ['Metrica', 'Valor'],
            ['Mejora Promedio', f'+{summary.get("avg_improvement_pct", 0):.1f}%'],
            ['Resultados DWSIM (Simple)', str(summary.get("total_simple_dwsim", 0))],
            ['Resultados DWSIM (RAG)', str(summary.get("total_rag_dwsim", 0))],
            ['Mejora DWSIM', f'+{summary.get("dwsim_improvement", 0)}'],
        ]
        
        rag_table = Table(rag_stats, colWidths=[2.5*inch, 1.5*inch])
        rag_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#00d4ff')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#21262d')),
        ]))
        story.append(rag_table)
    
    story.append(PageBreak())
    
    # ========== 5. INTEGRACION DWSIM ==========
    story.append(Paragraph("5. Integracion con DWSIM", styles['SectionTitle']))
    
    dwsim_text = """
    DWSIM es un simulador de procesos quimicos open source que permite modelar 
    operaciones unitarias como destilacion, intercambiadores de calor, reactores, 
    y equipos de separacion.
    
    La integracion con este proyecto permite:
    
    1. ACCESO A DATOS VALIDADOS: Propiedades termofisicas experimentales del 
       ThermoML directamente disponibles para simulacion.
    
    2. PROPERTY PACKAGES SOPORTADOS:
       - NRTL: Sistemas polares con equilibrio no ideal
       - UNIQUAC: Mezclas con enlaces de hidrogeno
       - Peng-Robinson: Gases y sistemas a alta presion
       - SRK: Hidrocarburos y gases
       - UNIFAC: Prediccion de coeficientes de actividad
       - CoolProp: Propiedades de referencia de alta precision
    
    3. FLUJO DE TRABAJO AUTOMATIZADO:
       - Consulta RAG para buscar propiedades
       - Importacion a flowsheet DWSIM
       - Simulacion con datos validados
       - Comparacion con experimentales
    """
    story.append(Paragraph(dwsim_text.replace('\n', ' ').strip(), styles['BodyText']))
    
    story.append(PageBreak())
    
    # ========== 6. CASO DE ESTUDIO ==========
    story.append(Paragraph("6. Caso de Estudio: Destilacion Etanol-Agua", styles['SectionTitle']))
    
    if case_study:
        story.append(Paragraph(f"Titulo: {case_study.get('title', 'N/A')}", styles['SubSection']))
        story.append(Paragraph(case_study.get('description', ''), styles['BodyText']))
        story.append(Paragraph(f"Sector: {case_study.get('industry', 'N/A')}", styles['BodyText']))
        story.append(Spacer(1, 0.2*inch))
        
        # Datos ThermoML
        thermoml_data = case_study.get('thermoml_data', {})
        story.append(Paragraph("6.1 Datos Experimentales Disponibles", styles['SubSection']))
        
        ethanol = thermoml_data.get('ethanol', {})
        water = thermoml_data.get('water', {})
        
        compound_data = [
            ['Compuesto', 'Formula', 'CAS', 'Fuentes Exp.'],
            [ethanol.get('name', 'Ethanol'), ethanol.get('formula', 'C2H6O'), 
             ethanol.get('cas', '64-17-5'), f'{ethanol.get("experimental_sources", 0):,}'],
            [water.get('name', 'Water'), water.get('formula', 'H2O'), 
             water.get('cas', '7732-18-5'), f'{water.get("experimental_sources", 0):,}'],
        ]
        
        compound_table = Table(compound_data, colWidths=[1.5*inch, 1*inch, 1.2*inch, 1.3*inch])
        compound_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e90ff')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#21262d')),
        ]))
        story.append(compound_table)
        story.append(Spacer(1, 0.2*inch))
        
        # Flujo de proceso
        process_flow = case_study.get('process_flow', {})
        if process_flow:
            story.append(Paragraph("6.2 Flujo de Proceso DWSIM", styles['SubSection']))
            
            # Equipos
            equipment = process_flow.get('equipment', {})
            equip_data = [['Tag', 'Equipo', 'Tipo']]
            for eq_id, eq in equipment.items():
                equip_data.append([eq.get('tag', ''), eq.get('name', ''), eq.get('type', '')])
            
            equip_table = Table(equip_data, colWidths=[1*inch, 2*inch, 2*inch])
            equip_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#00d4ff')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#21262d')),
            ]))
            story.append(equip_table)
            story.append(Spacer(1, 0.2*inch))
            
            # Validacion
            validation = process_flow.get('validation', {})
            if validation:
                story.append(Paragraph("6.3 Resultados Simulados vs Experimentales", styles['SubSection']))
                
                val_data = [['Parametro', 'Simulado', 'Experimental', 'Error %']]
                for comp in validation.get('comparison', []):
                    val_data.append([
                        f"{comp['symbol']} ({comp['parameter']})",
                        f"{comp['simulated']} {comp['unit']}",
                        f"{comp['experimental']} {comp['unit']}",
                        f"{comp['error_pct']:.2f}%"
                    ])
                
                val_table = Table(val_data, colWidths=[2*inch, 1.3*inch, 1.3*inch, 0.8*inch])
                val_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e90ff')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#21262d')),
                ]))
                story.append(val_table)
                story.append(Spacer(1, 0.1*inch))
                
                story.append(Paragraph(
                    f"Precision Global: {validation.get('overall_accuracy', 0):.2f}% | "
                    f"Error Maximo: {validation.get('max_error', 0):.2f}% | "
                    f"Property Package: {validation.get('property_package', 'NRTL')}",
                    styles['BodyText']
                ))
        
        # Valor para el Ingeniero
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph("6.4 Valor Agregado para el Ingeniero", styles['SubSection']))
        
        roi = case_study.get('roi_analysis', {})
        trad = roi.get('traditional_approach', {})
        dwsim_app = roi.get('dwsim_rag_approach', {})
        savings = roi.get('savings', {})
        
        value_data = [
            ['Metrica', 'Tradicional', 'DWSIM + RAG'],
            ['Tiempo de Proyecto', f'{trad.get("total_time_months", 18)} meses', 
             f'{dwsim_app.get("total_time_months", 4)} meses'],
            ['Iteraciones de Diseno', str(trad.get('iterations', 5)), 
             f'{dwsim_app.get("iterations", 15)}+'],
            ['Acceso a Datos', 'Manual/Semanas', 'Instantaneo'],
            ['Validacion', 'Experimental', 'NIST-TRC Validados'],
        ]
        
        value_table = Table(value_data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
        value_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#00d4ff')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#21262d')),
            ('BACKGROUND', (2, 1), (2, -1), colors.HexColor('#0d1117')),
        ]))
        story.append(value_table)
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph(
            f"Reduccion de tiempo: {savings.get('time_reduction_months', 14)} meses | "
            f"Datos experimentales: {thermoml_data.get('total_experimental_points', 0):,} puntos",
            styles['BodyText']
        ))
    
    story.append(PageBreak())
    
    # ========== 7. CONCLUSIONES ==========
    story.append(Paragraph("8. Conclusiones", styles['SectionTitle']))
    
    conclusiones = f"""
    Este proyecto demuestra la viabilidad de integrar fuentes de datos cientificos 
    heterogeneas con herramientas de simulacion industrial mediante un sistema RAG.
    
    LOGROS PRINCIPALES:
    
    1. Base de datos unificada con {total_entities:,} entidades cientificas
    
    2. Sistema RAG hibrido con +61.4% de mejora en precision de busqueda
    
    3. Integracion completa con DWSIM para simulacion de procesos
    
    4. Validacion de resultados con precision >99.7% contra datos experimentales
    
    5. Reduccion significativa en tiempo de desarrollo de proyectos
    
    TRABAJO FUTURO:
    
    - Expansion de la base de datos ThermoML
    - Integracion con modelos de lenguaje para consultas en lenguaje natural
    - API REST para acceso remoto
    - Interfaz web para visualizacion de datos
    """
    
    for line in conclusiones.strip().split('\n'):
        if line.strip():
            story.append(Paragraph(line.strip(), styles['BodyText']))
            story.append(Spacer(1, 4))
    
    story.append(PageBreak())
    
    # ========== 9. ANEXOS ==========
    story.append(Paragraph("9. Anexos", styles['SectionTitle']))
    
    story.append(Paragraph("9.1 Estructura del Proyecto", styles['SubSection']))
    
    estructura = """
    Grandes hitos de la ciencia/
    |-- dwsim_integration/          # Datos procesados para DWSIM
    |   |-- thermoml_compounds_full.json
    |   |-- dwsim_property_database.json
    |
    |-- materials_project/          # Datos Materials Project
    |   |-- materials_database.json
    |
    |-- oqmd/                       # Datos OQMD
    |   |-- oqmd_database.json
    |
    |-- rag_indexes/                # Indices RAG
    |   |-- chroma_db/
    |   |-- knowledge_graph.json
    |   |-- vector_index/
    |
    |-- reports/                    # Reportes generados
    |   |-- rag_comparison_report.json
    |   |-- roi_case_study.json
    |
    |-- ThermoML.v2020-09-30/       # Datos ThermoML originales
    |
    |-- generate_release_v2.3_dwsim.py   # Script principal
    |-- dashboard_proyecto_v2.html        # Dashboard HTML
    |-- README.md                         # Documentacion
    """
    
    for line in estructura.strip().split('\n'):
        story.append(Paragraph(line, styles['Code']))
    
    story.append(Spacer(1, 0.3*inch))
    story.append(Paragraph("9.2 Requisitos del Sistema", styles['SubSection']))
    
    requisitos = """
    - Python 3.10+
    - DWSIM 9.0+ (opcional, para simulacion)
    - Dependencias: chromadb, sentence-transformers, reportlab
    - RAM recomendada: 8 GB+
    - Espacio en disco: ~500 MB para datos
    """
    story.append(Paragraph(requisitos.replace('\n', ' ').strip(), styles['BodyText']))
    
    # ========== PIE DE PAGINA ==========
    story.append(Spacer(1, 1*inch))
    story.append(Paragraph("---", styles['BodyText']))
    story.append(Paragraph(
        f"Documento generado automaticamente el {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        styles['BodyText']
    ))
    story.append(Paragraph(
        f"Grandes Hitos de la Ciencia + DWSIM v{VERSION}",
        styles['BodyText']
    ))
    story.append(Paragraph(
        "Autor: Roberto Andres Flores Nunez | roberto.flores.n1987@gmail.com",
        styles['BodyText']
    ))
    
    # Construir PDF
    print("\n📄 Generando PDF...")
    doc.build(story)
    
    file_size = os.path.getsize(OUTPUT_FILE) / 1024
    print(f"\n✅ PDF generado exitosamente!")
    print(f"   Archivo: {OUTPUT_FILE}")
    print(f"   Tamano: {file_size:.1f} KB")
    
    return OUTPUT_FILE

if __name__ == "__main__":
    generate_pdf()
