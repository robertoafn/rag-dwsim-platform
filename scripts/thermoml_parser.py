#!/usr/bin/env python3
"""
=============================================================================
PARSER COMPLETO DE THERMOML v2020-09-30
Extrae propiedades termofísicas y las prepara para DWSIM
=============================================================================
Autor: Roberto Andrés Flores Núñez
Email: roberto.flores.n1987@gmail.com
Proyecto: Grandes Hitos de la Ciencia
=============================================================================
"""

import os
import json
from pathlib import Path
from collections import defaultdict
from datetime import datetime
from typing import Dict, List, Any, Optional


class ThermoMLParser:
    """Parser completo para archivos ThermoML JSON"""
    
    # Mapeo de propiedades ThermoML a DWSIM
    PROPERTY_MAP = {
        # Propiedades de Composición
        "Mole fraction": "MoleFraction",
        "Mass fraction": "MassFraction",
        "Molality, mol/kg": "Molality",
        
        # Presión de Vapor
        "Vapor pressure, kPa": "Vapor_Pressure",
        
        # Densidad
        "Mass density, kg/m3": "Liquid_Density",
        "Molar volume, m3/mol": "Molar_Volume",
        "Specific volume, m3/kg": "Specific_Volume",
        
        # Transporte
        "Viscosity, Pa*s": "Liquid_Viscosity",
        "Kinematic viscosity, m2/s": "Kinematic_Viscosity",
        "Thermal conductivity, W/(m*K)": "Liquid_Thermal_Conductivity",
        "Self-diffusion coefficient, m2/s": "Diffusion_Coefficient",
        
        # Calóricas
        "Molar heat capacity at constant pressure, J/(mol*K)": "Cp",
        "Specific heat capacity at constant pressure, J/(kg*K)": "Cp_Specific",
        "Molar enthalpy of vaporization, kJ/mol": "HVap",
        "Molar enthalpy of fusion, kJ/mol": "HFusion",
        "Molar enthalpy, kJ/mol": "Enthalpy",
        
        # Superficie
        "Surface tension liquid-gas, N/m": "Surface_Tension",
        "Surface tension, N/m": "Surface_Tension",
        
        # Ópticas/Eléctricas
        "Refractive index": "Refractive_Index",
        "Relative permittivity at zero frequency": "Dielectric_Constant",
        
        # Equilibrio
        "Activity coefficient": "Activity_Coefficient",
        "Henry's Law constant, kPa": "Henry_Constant",
        "Osmotic coefficient": "Osmotic_Coefficient",
        
        # Propiedades Críticas
        "Critical temperature, K": "Critical_Temperature",
        "Critical pressure, kPa": "Critical_Pressure",
        "Critical density, kg/m3": "Critical_Density",
        
        # Puntos de Transición
        "Normal boiling temperature, K": "Normal_Boiling_Point",
        "Triple point temperature, K": "Triple_Point_Temperature",
        "Melting temperature, K": "Melting_Point",
    }
    
    def __init__(self, base_path: str = "ThermoML.v2020-09-30"):
        self.base_path = Path(base_path)
        self.compounds = {}
        self.properties_data = defaultdict(list)
        self.statistics = defaultdict(int)
        self.measurements = []
        
    def parse_all(self, limit: Optional[int] = None) -> Dict[str, Any]:
        """Parsea todos los archivos ThermoML"""
        print("=" * 80)
        print("🔬 PARSING THERMOML v2020-09-30")
        print("=" * 80)
        
        publishers = ["10.1007", "10.1016", "10.1021"]
        all_data = []
        
        for pub in publishers:
            pub_dir = self.base_path / pub
            if not pub_dir.exists():
                print(f"⚠️  Directorio no encontrado: {pub_dir}")
                continue
                
            print(f"\n📚 Procesando {pub}...")
            
            # Usar JSON (más fácil de parsear)
            json_files = sorted(pub_dir.glob("*.json"))
            
            if limit:
                json_files = json_files[:limit]
                
            processed = 0
            for filepath in json_files:
                try:
                    data = self._parse_json(filepath)
                    
                    if data:
                        data["source_file"] = filepath.name
                        data["publisher"] = pub
                        data["doi"] = f"{pub}/{filepath.stem}"
                        all_data.append(data)
                        self.statistics["files_parsed"] += 1
                        processed += 1
                        
                except Exception as e:
                    self.statistics["parse_errors"] += 1
                    continue
                    
            print(f"   ✅ Procesados: {processed} archivos")
            
        return self._compile_results(all_data)
    
    def _parse_json(self, filepath: Path) -> Optional[Dict]:
        """Parsea archivo JSON de ThermoML"""
        with open(filepath, 'r', encoding='utf-8') as f:
            raw = json.load(f)
            
        result = {
            "compounds": [],
            "properties": [],
            "measurements": [],
            "citation": None
        }
        
        # Extraer citación
        if "Citation" in raw:
            cit = raw["Citation"]
            result["citation"] = {
                "title": cit.get("sTitle", ""),
                "authors": cit.get("sAuthor", []),
                "journal": cit.get("sPubName", ""),
                "year": cit.get("yrPubYr", ""),
                "doi": cit.get("sDOI", ""),
                "abstract": cit.get("sAbstract", "")[:500] if cit.get("sAbstract") else ""
            }
        
        # Extraer compuestos
        if "Compound" in raw:
            compounds = raw["Compound"]
            if not isinstance(compounds, list):
                compounds = [compounds]
            
            for comp in compounds:
                # Obtener nombre común (puede ser lista o string)
                name = comp.get("sCommonName", [])
                if isinstance(name, list):
                    name = name[0] if name else ""
                
                compound_info = {
                    "name": name,
                    "formula": comp.get("sFormulaMolec", ""),
                    "inchi": comp.get("sStandardInChI", ""),
                    "inchi_key": comp.get("sStandardInChIKey", ""),
                    "org_num": comp.get("RegNum", {}).get("nOrgNum", 0)
                }
                
                # Limpiar None values
                compound_info = {k: v for k, v in compound_info.items() if v}
                
                if compound_info.get("name") or compound_info.get("inchi_key"):
                    result["compounds"].append(compound_info)
                    
                    # Registrar en índice global por InChI Key
                    key = compound_info.get("inchi_key") or compound_info.get("name")
                    if key and key not in self.compounds:
                        self.compounds[key] = compound_info
                        self.statistics["unique_compounds"] += 1
                        
        # Extraer propiedades y mediciones de PureOrMixtureData
        if "PureOrMixtureData" in raw:
            pom_data = raw["PureOrMixtureData"]
            if not isinstance(pom_data, list):
                pom_data = [pom_data]
                
            for pom in pom_data:
                self._extract_properties(pom, result)
                    
        return result if result["compounds"] or result["properties"] else None
    
    def _extract_properties(self, pom: Dict, result: Dict):
        """Extrae propiedades de un PureOrMixtureData"""
        if "Property" not in pom:
            return
            
        props = pom["Property"]
        if not isinstance(props, list):
            props = [props]
            
        for prop in props:
            prop_info = self._parse_property(prop)
            if prop_info:
                result["properties"].append(prop_info)
                self.statistics[f"prop_{prop_info['name']}"] += 1
                
        # Extraer valores numéricos
        if "NumValues" in pom:
            num_vals = pom["NumValues"]
            if not isinstance(num_vals, list):
                num_vals = [num_vals]
                
            for nv in num_vals:
                measurement = self._parse_measurement(nv, props)
                if measurement:
                    result["measurements"].append(measurement)
                    self.measurements.append(measurement)
                    self.statistics["total_measurements"] += 1
    
    def _parse_property(self, prop: Dict) -> Optional[Dict]:
        """Parsea información de una propiedad"""
        if "Property-MethodID" not in prop:
            return None
            
        method_id = prop["Property-MethodID"]
        prop_group = method_id.get("PropertyGroup", {})
        
        # Buscar el tipo de propiedad en PropertyGroup
        prop_name = None
        method_name = None
        
        for key, value in prop_group.items():
            if key != "tml_elements" and isinstance(value, dict):
                prop_name = value.get("ePropName", key)
                method_name = value.get("eMethodName", "")
                break
                
        if not prop_name:
            return None
            
        return {
            "name": prop_name,
            "dwsim_name": self.PROPERTY_MAP.get(prop_name),
            "method": method_name,
            "phase": prop.get("PropPhaseID", {}).get("ePropPhase", "")
        }
    
    def _parse_measurement(self, nv: Dict, props: List) -> Optional[Dict]:
        """Parsea una medición numérica"""
        measurement = {
            "temperature_K": None,
            "pressure_kPa": None,
            "values": []
        }
        
        # Extraer variables (temperatura, presión)
        if "VariableValue" in nv:
            var_vals = nv["VariableValue"]
            if not isinstance(var_vals, list):
                var_vals = [var_vals]
                
            for vv in var_vals:
                var_num = vv.get("nVarNumber", 0)
                var_value = vv.get("nVarValue")
                
                # Por convención, var 1 suele ser temperatura
                if var_num == 1:
                    measurement["temperature_K"] = var_value
                elif var_num == 2:
                    measurement["pressure_kPa"] = var_value
                    
        # Extraer valores de propiedades
        if "PropertyValue" in nv:
            prop_vals = nv["PropertyValue"]
            if not isinstance(prop_vals, list):
                prop_vals = [prop_vals]
                
            for pv in prop_vals:
                prop_num = pv.get("nPropNumber", 1)
                value = pv.get("nPropValue")
                uncertainty = None
                
                if "CombinedUncertainty" in pv:
                    uncertainty = pv["CombinedUncertainty"].get("nCombExpandUncertValue")
                    
                if value is not None:
                    measurement["values"].append({
                        "property_number": prop_num,
                        "value": value,
                        "uncertainty": uncertainty
                    })
                    
        return measurement if measurement["values"] else None
    
    def _compile_results(self, all_data: List[Dict]) -> Dict[str, Any]:
        """Compila resultados finales"""
        
        # Agrupar propiedades
        property_counts = defaultdict(int)
        for data in all_data:
            for prop in data.get("properties", []):
                property_counts[prop.get("name", "Unknown")] += 1
                
        # Estadísticas de compuestos por fórmula
        formula_counts = defaultdict(int)
        for key, comp in self.compounds.items():
            formula = comp.get("formula", "Unknown")
            formula_counts[formula] += 1
                
        report = {
            "metadata": {
                "source": "ThermoML v2020-09-30",
                "parsed_date": datetime.now().isoformat(),
                "author": "Roberto Andrés Flores Núñez",
                "email": "roberto.flores.n1987@gmail.com",
                "project": "Grandes Hitos de la Ciencia"
            },
            "statistics": {
                "total_files": self.statistics["files_parsed"],
                "parse_errors": self.statistics["parse_errors"],
                "total_measurements": self.statistics["total_measurements"],
                "unique_compounds": len(self.compounds),
                "unique_properties": len(property_counts)
            },
            "compounds": list(self.compounds.values())[:2000],  # Limitar para JSON
            "property_counts": dict(sorted(
                property_counts.items(), 
                key=lambda x: -x[1]
            )[:30]),
            "dwsim_mapping": {
                k: v for k, v in self.PROPERTY_MAP.items() 
                if k in property_counts
            },
            "top_formulas": dict(sorted(
                formula_counts.items(),
                key=lambda x: -x[1]
            )[:50])
        }
        
        return report
    
    def export_for_dwsim(self, output_file: str = "dwsim_integration/thermoml_dwsim_compounds.json"):
        """Exporta compuestos en formato compatible con DWSIM"""
        
        # Asegurar que el directorio existe
        Path(output_file).parent.mkdir(parents=True, exist_ok=True)
        
        dwsim_compounds = []
        
        for i, (key, comp) in enumerate(self.compounds.items()):
            dwsim_comp = {
                "ID": i + 1,
                "Name": comp.get("name", ""),
                "Formula": comp.get("formula", ""),
                "InChI": comp.get("inchi", ""),
                "InChIKey": comp.get("inchi_key", ""),
                "Source": "ThermoML v2020-09-30",
                "Properties": {}
            }
            
            dwsim_compounds.append(dwsim_comp)
            
        output = {
            "metadata": {
                "generated": datetime.now().isoformat(),
                "source": "ThermoML v2020-09-30",
                "format": "DWSIM Compatible",
                "total_compounds": len(dwsim_compounds),
                "author": "Roberto Andrés Flores Núñez",
                "project": "Grandes Hitos de la Ciencia"
            },
            "compounds": dwsim_compounds
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
            
        print(f"✅ Exportados {len(dwsim_compounds)} compuestos a {output_file}")
        
        return output_file


def main():
    """Función principal"""
    print("\n" + "=" * 80)
    print("🌟 GRANDES HITOS DE LA CIENCIA")
    print("   Parser ThermoML → DWSIM")
    print("=" * 80)
    print(f"Autor: Roberto Andrés Flores Núñez")
    print(f"Email: roberto.flores.n1987@gmail.com")
    print("=" * 80)
    
    parser = ThermoMLParser()
    
    # Parsear todos los archivos (limitar a 200 para demo rápido)
    report = parser.parse_all(limit=200)
    
    # Guardar reporte
    report_file = "dwsim_integration/thermoml_parsed_report.json"
    Path(report_file).parent.mkdir(parents=True, exist_ok=True)
    
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"\n✅ Reporte guardado: {report_file}")
    
    # Exportar para DWSIM
    parser.export_for_dwsim()
    
    # Mostrar estadísticas
    print("\n" + "=" * 80)
    print("📊 ESTADÍSTICAS")
    print("=" * 80)
    print(f"Archivos parseados: {report['statistics']['total_files']}")
    print(f"Compuestos únicos: {report['statistics']['unique_compounds']}")
    print(f"Propiedades únicas: {report['statistics']['unique_properties']}")
    print(f"Total mediciones: {report['statistics']['total_measurements']}")
    
    print("\n📈 Top 10 Propiedades:")
    for i, (prop, count) in enumerate(list(report['property_counts'].items())[:10]):
        dwsim_name = report['dwsim_mapping'].get(prop, "N/A")
        print(f"   {i+1}. {prop}: {count} ({dwsim_name})")
        
    print("\n🧪 Top 10 Fórmulas:")
    for i, (formula, count) in enumerate(list(report['top_formulas'].items())[:10]):
        print(f"   {i+1}. {formula}: {count} compuestos")
        
    return report


if __name__ == "__main__":
    main()
