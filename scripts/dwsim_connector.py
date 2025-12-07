#!/usr/bin/env python3
"""
=============================================================================
CONECTOR DWSIM - Integración de Base de Datos Termofísica
=============================================================================
Genera archivos de base de datos compatibles con DWSIM desde ThermoML
y otras fuentes científicas del proyecto.
=============================================================================
Autor: Roberto Andrés Flores Núñez
Email: roberto.flores.n1987@gmail.com
Proyecto: Grandes Hitos de la Ciencia
=============================================================================
"""

import json
import os
from pathlib import Path
from dataclasses import dataclass, asdict, field
from typing import Dict, List, Any, Optional
from datetime import datetime


@dataclass
class DWSIMProperty:
    """Propiedad termofísica compatible con DWSIM"""
    name: str
    value: float
    unit: str
    temperature_K: Optional[float] = None
    pressure_kPa: Optional[float] = None
    uncertainty: Optional[float] = None
    source: str = "ThermoML"
    

@dataclass
class DWSIMCompound:
    """Compuesto químico con propiedades para DWSIM"""
    id: int
    name: str
    formula: str = ""
    cas_number: str = ""
    inchi: str = ""
    inchi_key: str = ""
    smiles: str = ""
    molecular_weight: float = 0.0
    
    # Propiedades críticas
    critical_temperature_K: Optional[float] = None
    critical_pressure_kPa: Optional[float] = None
    critical_volume_m3_mol: Optional[float] = None
    acentric_factor: Optional[float] = None
    
    # Propiedades normales
    normal_boiling_point_K: Optional[float] = None
    melting_point_K: Optional[float] = None
    triple_point_temperature_K: Optional[float] = None
    triple_point_pressure_kPa: Optional[float] = None
    
    # Entalpías
    enthalpy_formation_kJ_mol: Optional[float] = None
    enthalpy_vaporization_kJ_mol: Optional[float] = None
    enthalpy_fusion_kJ_mol: Optional[float] = None
    
    # Coeficientes (arrays para correlaciones)
    vapor_pressure_coeffs: List[float] = field(default_factory=list)
    liquid_density_coeffs: List[float] = field(default_factory=list)
    heat_capacity_coeffs: List[float] = field(default_factory=list)
    viscosity_coeffs: List[float] = field(default_factory=list)
    thermal_conductivity_coeffs: List[float] = field(default_factory=list)
    
    # Metadatos
    source: str = "ThermoML v2020-09-30"
    source_doi: str = ""
    properties: List[DWSIMProperty] = field(default_factory=list)


class DWSIMConnector:
    """Conector para generar bases de datos compatibles con DWSIM"""
    
    # Unidades estándar DWSIM
    DWSIM_UNITS = {
        "Temperature": "K",
        "Pressure": "Pa",
        "Volume": "m3",
        "Density": "kg/m3",
        "Viscosity": "Pa.s",
        "ThermalConductivity": "W/(m.K)",
        "HeatCapacity": "J/(mol.K)",
        "Enthalpy": "kJ/mol",
        "SurfaceTension": "N/m"
    }
    
    def __init__(self, output_dir: str = "dwsim_integration"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.compounds: Dict[str, DWSIMCompound] = {}
        self.statistics = {
            "compounds_processed": 0,
            "properties_extracted": 0,
            "sources_used": set()
        }
        
    def load_thermoml_data(self, thermoml_file: str = "dwsim_integration/thermoml_dwsim_compounds.json"):
        """Carga datos desde ThermoML parseado"""
        if not Path(thermoml_file).exists():
            print(f"⚠️  Archivo no encontrado: {thermoml_file}")
            print("   Ejecute primero: python thermoml_parser.py")
            return False
            
        print(f"📥 Cargando: {thermoml_file}")
        
        with open(thermoml_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        for comp in data.get("compounds", []):
            dwsim_comp = DWSIMCompound(
                id=comp.get("ID", 0),
                name=comp.get("Name", ""),
                formula=comp.get("Formula", ""),
                inchi=comp.get("InChI", ""),
                inchi_key=comp.get("InChIKey", ""),
                source="ThermoML v2020-09-30"
            )
            
            # Usar InChIKey como identificador único
            key = comp.get("InChIKey") or comp.get("Name", "")
            if key:
                self.compounds[key] = dwsim_comp
                self.statistics["compounds_processed"] += 1
                
        print(f"   ✅ Cargados: {len(self.compounds)} compuestos")
        return True
        
    def load_materials_project_data(self, mp_file: str = "materials_project/materials_database.json"):
        """Carga datos desde Materials Project"""
        if not Path(mp_file).exists():
            print(f"⚠️  Materials Project no encontrado: {mp_file}")
            return False
            
        print(f"📥 Cargando: {mp_file}")
        
        with open(mp_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        materials = data.get("materials", [])
        added = 0
        
        for mat in materials[:1000]:  # Limitar para demo
            formula = mat.get("formula_pretty", "")
            if not formula:
                continue
                
            # Solo agregar si no existe
            if formula not in self.compounds:
                dwsim_comp = DWSIMCompound(
                    id=len(self.compounds) + 1,
                    name=formula,
                    formula=formula,
                    source="Materials Project"
                )
                
                # Agregar propiedades de estado sólido si existen
                if "formation_energy_per_atom" in mat:
                    dwsim_comp.enthalpy_formation_kJ_mol = mat["formation_energy_per_atom"] * 96.485
                    
                self.compounds[formula] = dwsim_comp
                added += 1
                
        print(f"   ✅ Agregados: {added} materiales")
        self.statistics["sources_used"].add("Materials Project")
        return True
        
    def load_oqmd_data(self, oqmd_file: str = "oqmd/oqmd_database.json"):
        """Carga datos desde OQMD"""
        if not Path(oqmd_file).exists():
            print(f"⚠️  OQMD no encontrado: {oqmd_file}")
            return False
            
        print(f"📥 Cargando: {oqmd_file}")
        
        with open(oqmd_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        entries = data.get("entries", [])
        added = 0
        
        for entry in entries[:500]:  # Limitar
            formula = entry.get("name", "")
            if not formula or formula in self.compounds:
                continue
                
            dwsim_comp = DWSIMCompound(
                id=len(self.compounds) + 1,
                name=formula,
                formula=formula,
                source="OQMD"
            )
            
            if "delta_e" in entry:
                dwsim_comp.enthalpy_formation_kJ_mol = entry["delta_e"] * 96.485
                
            self.compounds[formula] = dwsim_comp
            added += 1
            
        print(f"   ✅ Agregados: {added} entradas OQMD")
        self.statistics["sources_used"].add("OQMD")
        return True
        
    def load_periodic_table_data(self, elements_file: str = "nobel_elements.json"):
        """Carga datos de elementos del proyecto Nobel"""
        if not Path(elements_file).exists():
            print(f"⚠️  Elementos no encontrado: {elements_file}")
            return False
            
        print(f"📥 Cargando: {elements_file}")
        
        with open(elements_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        elements = data.get("elements", [])
        added = 0
        
        for elem in elements:
            symbol = elem.get("symbol", "")
            if not symbol or symbol in self.compounds:
                continue
                
            dwsim_comp = DWSIMCompound(
                id=len(self.compounds) + 1,
                name=elem.get("name", symbol),
                formula=symbol,
                molecular_weight=elem.get("atomic_mass", 0.0),
                source="Nobel Elements"
            )
            
            # Punto de fusión
            if "melting_point" in elem:
                dwsim_comp.melting_point_K = elem["melting_point"]
                
            # Punto de ebullición
            if "boiling_point" in elem:
                dwsim_comp.normal_boiling_point_K = elem["boiling_point"]
                
            self.compounds[symbol] = dwsim_comp
            added += 1
            
        print(f"   ✅ Agregados: {added} elementos")
        self.statistics["sources_used"].add("Nobel Elements")
        return True
        
    def enrich_with_pubchem(self, pubchem_file: str = "Proyecto anterior Tabla Periodica/PubChemElements_all.csv"):
        """Enriquece con datos de PubChem"""
        if not Path(pubchem_file).exists():
            print(f"⚠️  PubChem no encontrado: {pubchem_file}")
            return False
            
        print(f"📥 Enriqueciendo desde: {pubchem_file}")
        
        import csv
        
        enriched = 0
        with open(pubchem_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            for row in reader:
                symbol = row.get("Symbol", "")
                if symbol in self.compounds:
                    comp = self.compounds[symbol]
                    
                    # Enriquecer con datos de PubChem
                    if row.get("AtomicMass"):
                        try:
                            comp.molecular_weight = float(row["AtomicMass"].split()[0])
                        except:
                            pass
                            
                    if row.get("MeltingPoint"):
                        try:
                            comp.melting_point_K = float(row["MeltingPoint"].split()[0])
                        except:
                            pass
                            
                    if row.get("BoilingPoint"):
                        try:
                            comp.normal_boiling_point_K = float(row["BoilingPoint"].split()[0])
                        except:
                            pass
                            
                    enriched += 1
                    
        print(f"   ✅ Enriquecidos: {enriched} compuestos")
        self.statistics["sources_used"].add("PubChem")
        return True
        
    def generate_dwsim_database(self, output_file: str = None) -> str:
        """Genera base de datos JSON compatible con DWSIM"""
        
        if output_file is None:
            output_file = self.output_dir / "dwsim_complete_database.json"
            
        print(f"\n🔧 Generando base de datos DWSIM...")
        
        # Convertir a formato exportable
        compounds_list = []
        for key, comp in self.compounds.items():
            comp_dict = asdict(comp)
            
            # Convertir propiedades a diccionario
            if comp.properties:
                comp_dict["properties"] = [asdict(p) for p in comp.properties]
            else:
                del comp_dict["properties"]
                
            # Limpiar campos vacíos
            comp_dict = {k: v for k, v in comp_dict.items() 
                        if v is not None and v != "" and v != [] and v != 0.0}
            
            compounds_list.append(comp_dict)
            
        database = {
            "metadata": {
                "name": "DWSIM Thermophysical Database",
                "version": "1.0.0",
                "generated": datetime.now().isoformat(),
                "author": "Roberto Andrés Flores Núñez",
                "email": "roberto.flores.n1987@gmail.com",
                "project": "Grandes Hitos de la Ciencia",
                "sources": list(self.statistics["sources_used"]),
                "total_compounds": len(compounds_list),
                "description": "Base de datos integrada de propiedades termofísicas para DWSIM"
            },
            "units": self.DWSIM_UNITS,
            "compounds": compounds_list
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(database, f, indent=2, ensure_ascii=False)
            
        print(f"✅ Base de datos DWSIM generada: {output_file}")
        print(f"   Total compuestos: {len(compounds_list)}")
        print(f"   Fuentes: {', '.join(self.statistics['sources_used'])}")
        
        return str(output_file)
        
    def generate_dwsim_xml(self, output_file: str = None) -> str:
        """Genera base de datos XML compatible con DWSIM (formato nativo)"""
        
        if output_file is None:
            output_file = self.output_dir / "dwsim_compounds.xml"
            
        print(f"\n🔧 Generando XML para DWSIM...")
        
        xml_lines = [
            '<?xml version="1.0" encoding="utf-8"?>',
            '<CompoundDatabase>',
            f'  <Metadata>',
            f'    <Name>Grandes Hitos - DWSIM Database</Name>',
            f'    <Generated>{datetime.now().isoformat()}</Generated>',
            f'    <Author>Roberto Andrés Flores Núñez</Author>',
            f'    <TotalCompounds>{len(self.compounds)}</TotalCompounds>',
            f'  </Metadata>',
            '  <Compounds>'
        ]
        
        for key, comp in list(self.compounds.items())[:500]:  # Limitar
            xml_lines.extend([
                f'    <Compound ID="{comp.id}">',
                f'      <Name>{self._escape_xml(comp.name)}</Name>',
                f'      <Formula>{self._escape_xml(comp.formula)}</Formula>',
            ])
            
            if comp.molecular_weight > 0:
                xml_lines.append(f'      <MolecularWeight>{comp.molecular_weight}</MolecularWeight>')
                
            if comp.critical_temperature_K:
                xml_lines.append(f'      <CriticalTemperature unit="K">{comp.critical_temperature_K}</CriticalTemperature>')
                
            if comp.critical_pressure_kPa:
                xml_lines.append(f'      <CriticalPressure unit="Pa">{comp.critical_pressure_kPa * 1000}</CriticalPressure>')
                
            if comp.normal_boiling_point_K:
                xml_lines.append(f'      <NormalBoilingPoint unit="K">{comp.normal_boiling_point_K}</NormalBoilingPoint>')
                
            if comp.melting_point_K:
                xml_lines.append(f'      <MeltingPoint unit="K">{comp.melting_point_K}</MeltingPoint>')
                
            if comp.inchi:
                xml_lines.append(f'      <InChI>{self._escape_xml(comp.inchi)}</InChI>')
                
            if comp.inchi_key:
                xml_lines.append(f'      <InChIKey>{comp.inchi_key}</InChIKey>')
                
            xml_lines.extend([
                f'      <Source>{comp.source}</Source>',
                '    </Compound>'
            ])
            
        xml_lines.extend([
            '  </Compounds>',
            '</CompoundDatabase>'
        ])
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(xml_lines))
            
        print(f"✅ XML DWSIM generado: {output_file}")
        return str(output_file)
        
    def _escape_xml(self, text: str) -> str:
        """Escapa caracteres especiales XML"""
        if not text:
            return ""
        return (text.replace("&", "&amp;")
                   .replace("<", "&lt;")
                   .replace(">", "&gt;")
                   .replace('"', "&quot;")
                   .replace("'", "&apos;"))
                   
    def generate_report(self) -> Dict:
        """Genera reporte de la base de datos"""
        
        # Contar por fuente
        source_counts = {}
        for comp in self.compounds.values():
            source = comp.source
            source_counts[source] = source_counts.get(source, 0) + 1
            
        # Contar compuestos con propiedades específicas
        props_count = {
            "with_critical_T": 0,
            "with_critical_P": 0,
            "with_boiling_point": 0,
            "with_melting_point": 0,
            "with_molecular_weight": 0,
            "with_inchi": 0
        }
        
        for comp in self.compounds.values():
            if comp.critical_temperature_K:
                props_count["with_critical_T"] += 1
            if comp.critical_pressure_kPa:
                props_count["with_critical_P"] += 1
            if comp.normal_boiling_point_K:
                props_count["with_boiling_point"] += 1
            if comp.melting_point_K:
                props_count["with_melting_point"] += 1
            if comp.molecular_weight > 0:
                props_count["with_molecular_weight"] += 1
            if comp.inchi:
                props_count["with_inchi"] += 1
                
        report = {
            "summary": {
                "total_compounds": len(self.compounds),
                "sources_used": list(self.statistics["sources_used"]),
                "generated": datetime.now().isoformat()
            },
            "by_source": source_counts,
            "property_coverage": props_count
        }
        
        # Guardar reporte
        report_file = self.output_dir / "dwsim_database_report.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
            
        print(f"\n📊 Reporte guardado: {report_file}")
        
        return report


def main():
    """Función principal"""
    print("\n" + "=" * 80)
    print("🌟 GRANDES HITOS DE LA CIENCIA")
    print("   Conector DWSIM - Integración de Datos")
    print("=" * 80)
    print(f"Autor: Roberto Andrés Flores Núñez")
    print(f"Email: roberto.flores.n1987@gmail.com")
    print("=" * 80)
    
    connector = DWSIMConnector()
    
    # Cargar todas las fuentes disponibles
    print("\n📚 CARGANDO FUENTES DE DATOS...")
    print("-" * 40)
    
    # 1. ThermoML (fuente principal)
    connector.load_thermoml_data()
    
    # 2. Materials Project
    connector.load_materials_project_data()
    
    # 3. OQMD
    connector.load_oqmd_data()
    
    # 4. Elementos Nobel
    connector.load_periodic_table_data()
    
    # 5. Enriquecer con PubChem
    connector.enrich_with_pubchem()
    
    # Generar bases de datos
    print("\n" + "=" * 80)
    print("📤 GENERANDO ARCHIVOS DWSIM...")
    print("-" * 40)
    
    # JSON
    connector.generate_dwsim_database()
    
    # XML
    connector.generate_dwsim_xml()
    
    # Reporte
    report = connector.generate_report()
    
    # Mostrar resumen
    print("\n" + "=" * 80)
    print("📊 RESUMEN FINAL")
    print("=" * 80)
    print(f"Total compuestos: {report['summary']['total_compounds']}")
    print(f"Fuentes utilizadas: {len(report['summary']['sources_used'])}")
    
    print("\n📈 Por fuente:")
    for source, count in report['by_source'].items():
        print(f"   - {source}: {count}")
        
    print("\n🔬 Cobertura de propiedades:")
    for prop, count in report['property_coverage'].items():
        prop_name = prop.replace("with_", "").replace("_", " ").title()
        pct = (count / report['summary']['total_compounds'] * 100) if report['summary']['total_compounds'] > 0 else 0
        print(f"   - {prop_name}: {count} ({pct:.1f}%)")
        
    print("\n✅ ¡Integración DWSIM completada!")
    print("=" * 80)
    
    return report


if __name__ == "__main__":
    main()
