#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ThermoML to DWSIM Integration Flow
===================================

Autor: Roberto Andres Flores Nunez
Email: roberto.flores.n1987@gmail.com
Fecha: Diciembre 6, 2025

Este script extrae propiedades termofísicas de ThermoML y las convierte
a formatos compatibles con DWSIM para simulaciOn industrial.

Flujo:
1. Escanear datasets ThermoML
2. Extraer propiedades termofísicas (densidad, viscosidad, etc.)
3. Organizar por compuesto químico
4. Relacionar con Premios Nobel (si aplica)
5. Exportar a formato DWSIM-compatible (JSON/XML)
6. Generar reporte de integraciOn
"""

import sys
import io
# Force UTF-8 encoding for Windows console
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import os
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Any, Optional
from collections import defaultdict
from datetime import datetime
import hashlib


class ThermoMLProperty:
    """Representa una propiedad termofísica de ThermoML"""
    
    def __init__(self, property_name: str, value: float, unit: str, 
                 temperature: Optional[float] = None, 
                 pressure: Optional[float] = None,
                 uncertainty: Optional[float] = None):
        self.property_name = property_name
        self.value = value
        self.unit = unit
        self.temperature = temperature  # K
        self.pressure = pressure        # Pa
        self.uncertainty = uncertainty
        self.source_doi = None
        
    def to_dict(self) -> Dict:
        """Convierte a diccionario"""
        return {
            'property': self.property_name,
            'value': self.value,
            'unit': self.unit,
            'temperature_K': self.temperature,
            'pressure_Pa': self.pressure,
            'uncertainty': self.uncertainty,
            'source_doi': self.source_doi
        }


class Compound:
    """Representa un compuesto químico con sus propiedades"""
    
    def __init__(self, name: str, formula: str = None, cas_number: str = None):
        self.name = name
        self.formula = formula
        self.cas_number = cas_number
        self.properties: List[ThermoMLProperty] = []
        self.nobel_relation = None
        
    def add_property(self, prop: ThermoMLProperty):
        """Agrega una propiedad termofísica"""
        self.properties.append(prop)
        
    def to_dict(self) -> Dict:
        """Convierte a diccionario"""
        return {
            'name': self.name,
            'formula': self.formula,
            'cas_number': self.cas_number,
            'nobel_relation': self.nobel_relation,
            'properties_count': len(self.properties),
            'properties': [p.to_dict() for p in self.properties]
        }
        
    def to_dwsim_json(self) -> Dict:
        """Convierte a formato DWSIM JSON"""
        # Agrupar propiedades por tipo
        props_by_type = defaultdict(list)
        for prop in self.properties:
            props_by_type[prop.property_name].append({
                'value': prop.value,
                'unit': prop.unit,
                'temperature': prop.temperature,
                'pressure': prop.pressure
            })
        
        return {
            'CompoundName': self.name,
            'Formula': self.formula or '',
            'CASNumber': self.cas_number or '',
            'Properties': dict(props_by_type),
            'DataSource': 'ThermoML-NIST',
            'NobelRelation': self.nobel_relation
        }


class ThermoMLExtractor:
    """Extrae datos de archivos ThermoML"""
    
    def __init__(self, thermoml_dir: str):
        self.thermoml_dir = Path(thermoml_dir)
        self.compounds: Dict[str, Compound] = {}
        self.statistics = {
            'total_files': 0,
            'processed_files': 0,
            'total_compounds': 0,
            'total_properties': 0,
            'errors': []
        }
        
    def scan_datasets(self) -> List[Path]:
        """Escanea todos los datasets ThermoML disponibles"""
        datasets = []
        
        for publisher in ['10.1007', '10.1016', '10.1021']:
            pub_dir = self.thermoml_dir / publisher
            if pub_dir.exists():
                json_files = list(pub_dir.glob('*.json'))
                datasets.extend(json_files)
                print(f"OK {publisher}: {len(json_files)} datasets encontrados")
        
        self.statistics['total_files'] = len(datasets)
        return datasets
    
    def extract_from_json(self, json_file: Path) -> List[Compound]:
        """Extrae propiedades de un archivo JSON ThermoML"""
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Extraer informaciOn del compuesto
            # Nota: La estructura exacta depende del formato ThermoML
            # Aquí se muestra un ejemplo generico
            
            compounds_extracted = []
            
            # Intentar extraer del formato estándar ThermoML
            if isinstance(data, dict):
                # Buscar compuestos en la estructura
                if 'Compound' in data:
                    comp_data = data['Compound']
                    if isinstance(comp_data, list):
                        for comp in comp_data:
                            compounds_extracted.extend(self._parse_compound(comp, json_file))
                    else:
                        compounds_extracted.extend(self._parse_compound(comp_data, json_file))
                
                # SIEMPRE buscar propiedades en PureOrMixtureData (no elif!)
                if 'PureOrMixtureData' in data:
                    # Procesar datos de mezclas o puros para extraer propiedades
                    compounds_extracted.extend(self._parse_pure_mixture_data(data, json_file))
            
            self.statistics['processed_files'] += 1
            return compounds_extracted
            
        except Exception as e:
            self.statistics['errors'].append(f"{json_file.name}: {str(e)}")
            return []
    
    def _parse_compound(self, comp_data: Dict, source_file: Path) -> List[Compound]:
        """Parsea informaciOn de un compuesto desde la estructura ThermoML real"""
        compounds = []
        
        try:
            # Extraer nombre del compuesto
            common_name = comp_data.get('sCommonName', comp_data.get('sStandardInChI', 'Unknown'))
            if isinstance(common_name, list):
                name = common_name[0] if common_name else 'Unknown'
            else:
                name = common_name
            
            # Extraer fOrmula química (campo correcto es sFormulaMolec)
            formula = comp_data.get('sFormulaMolec', comp_data.get('sMolecularFormula', ''))
            
            # Extraer CAS number
            reg_num = comp_data.get('RegNum', {})
            if isinstance(reg_num, dict):
                cas = reg_num.get('nCASRN', '')
            else:
                cas = ''
            
            compound = Compound(name=str(name), formula=str(formula), cas_number=str(cas) if cas else '')
            compounds.append(compound)
            
        except Exception as e:
            self.statistics['errors'].append(f"Parse compound error: {str(e)}")
        
        return compounds
    
    def _parse_property(self, prop_data: Dict, source_file: Path) -> Optional[ThermoMLProperty]:
        """Parsea una propiedad termofísica de PureOrMixtureData"""
        try:
            # Extraer nombre de la propiedad desde Property
            prop_info = prop_data.get('Property', {})
            if isinstance(prop_info, list):
                prop_info = prop_info[0] if prop_info else {}
            
            # Extraer tipo de propiedad
            prop_method = prop_info.get('PropertyMethodID', {})
            if isinstance(prop_method, dict):
                prop_group = prop_method.get('PropertyGroup', {})
                if isinstance(prop_group, dict):
                    prop_name = list(prop_group.keys())[0] if prop_group else 'Unknown'
                else:
                    prop_name = 'Unknown'
            else:
                prop_name = 'Unknown'
            
            # Extraer valores de NumValues
            num_values = prop_data.get('NumValues', [])
            if not isinstance(num_values, list):
                num_values = [num_values]
            
            if not num_values:
                return None
                
            num_val = num_values[0]
            if not isinstance(num_val, dict):
                return None
                
            # Extraer PropertyValue
            prop_values = num_val.get('PropertyValue', [])
            if not isinstance(prop_values, list):
                prop_values = [prop_values]
            
            if not prop_values:
                return None
                
            pv = prop_values[0]
            if not isinstance(pv, dict):
                return None
            
            value = pv.get('nPropValue', 0)
            
            # Extraer temperatura y presiOn de VariableValue
            var_values = num_val.get('VariableValue', [])
            if not isinstance(var_values, list):
                var_values = [var_values]
            
            temp = None
            pressure = None
            for vv in var_values:
                if not isinstance(vv, dict):
                    continue
                var_num = vv.get('nVarNumber')
                var_val = vv.get('nVarValue')
                if var_num == 2:  # Temperature usually var 2
                    temp = var_val
                elif var_num == 3:  # Pressure usually var 3
                    pressure = var_val
            
            # Extraer incertidumbre
            unc_data = pv.get('CombinedUncertainty', {})
            uncertainty = unc_data.get('nCombExpandUncertValue') if isinstance(unc_data, dict) else None
            
            prop = ThermoMLProperty(
                property_name=str(prop_name),
                value=float(value) if value else 0.0,
                unit='',
                temperature=float(temp) if temp else None,
                pressure=float(pressure) if pressure else None,
                uncertainty=float(uncertainty) if uncertainty else None
            )
            
            # Agregar DOI de fuente
            doi = source_file.parent.name + '/' + source_file.stem
            prop.source_doi = doi
            
            self.statistics['total_properties'] += 1
            return prop
            
        except Exception as e:
            return None
    
    def _parse_pure_mixture_data(self, data: Dict, json_file: Path) -> List[Compound]:
        """Parsea datos de PureOrMixtureData con la estructura real de ThermoML"""
        compounds = []
        compound_map = {}  # Mapeo de nOrgNum a Compound
        
        try:
            # Primero, obtener informaciOn de Compound
            compounds_data = data.get('Compound', [])
            if not isinstance(compounds_data, list):
                compounds_data = [compounds_data]
            
            for comp_data in compounds_data:
                parsed = self._parse_compound(comp_data, json_file)
                for compound in parsed:
                    # Usar el RegNum.nOrgNum como clave
                    reg_num = comp_data.get('RegNum', {})
                    org_num = reg_num.get('nOrgNum', len(compound_map) + 1)
                    compound_map[org_num] = compound
            
            # Luego, procesar PureOrMixtureData para propiedades
            pure_mixture = data.get('PureOrMixtureData', [])
            if not isinstance(pure_mixture, list):
                pure_mixture = [pure_mixture]
            
            for pm_data in pure_mixture:
                # Relacionar componentes con propiedades
                components = pm_data.get('Component', [])
                if not isinstance(components, list):
                    components = [components]
                
                # Obtener los numeros de organizaciOn de componentes
                component_orgs = []
                for comp in components:
                    reg_num = comp.get('RegNum', {})
                    if isinstance(reg_num, dict):
                        org_num = reg_num.get('nOrgNum')
                        if org_num:
                            component_orgs.append(org_num)
                
                # Extraer propiedades y asignarlas a compuestos
                properties = self._parse_all_properties(pm_data, json_file)
                
                if properties and component_orgs:
                    # Asignar propiedades al primer componente
                    org_num = component_orgs[0]
                    if org_num in compound_map:
                        for prop in properties:
                            compound_map[org_num].add_property(prop)
            
            # Si no hay compuestos mapeados, crear entradas genericas
            if not compound_map:
                # Crear un compuesto generico por cada PureOrMixtureData
                for idx, pm_data in enumerate(pure_mixture, 1):
                    compound = Compound(
                        name=f"Compound_{idx}",
                        formula='',
                        cas_number=''
                    )
                    prop = self._parse_property(pm_data, json_file)
                    if prop:
                        compound.add_property(prop)
                    compound_map[idx] = compound
            
            compounds = list(compound_map.values())
        
        except Exception as e:
            self.statistics['errors'].append(f"Parse pure/mixture error: {str(e)}")
        
        return compounds
    
    def _parse_all_properties(self, pm_data: Dict, source_file: Path) -> List[ThermoMLProperty]:
        """Parsea TODAS las propiedades termofísicas de un PureOrMixtureData"""
        all_properties = []
        
        try:
            # Verificar si pm_data tiene NumValues
            num_values = pm_data.get('NumValues', [])
            if not num_values:
                return []  # No hay valores numéricos
            
            # Verificar que sea lista
            if not isinstance(num_values, list):
                num_values = [num_values]
            
            # Extraer información de la propiedad
            prop_info = pm_data.get('Property', {})
            if isinstance(prop_info, list):
                prop_info = prop_info[0] if prop_info else {}
            
            # Extraer tipo de propiedad - campo puede ser 'Property-MethodID' o 'PropertyMethodID'
            prop_method = prop_info.get('Property-MethodID') or prop_info.get('PropertyMethodID', {})
            prop_name = 'Unknown'
            if isinstance(prop_method, dict):
                prop_group = prop_method.get('PropertyGroup', {})
                if isinstance(prop_group, dict):
                    # Buscar en los subgrupos (CompositionAtPhaseEquilibrium, VolumetricProp, etc.)
                    for group_key, group_val in prop_group.items():
                        if group_key == 'tml_elements':
                            continue
                        if isinstance(group_val, dict):
                            # El nombre real está en ePropName
                            prop_name = group_val.get('ePropName', group_key)
                            break
            
            # Procesar cada conjunto de valores NumValues
            for num_val in num_values:
                if not isinstance(num_val, dict):
                    continue
                
                # Extraer PropertyValue
                prop_values = num_val.get('PropertyValue', [])
                if not isinstance(prop_values, list):
                    prop_values = [prop_values]
                
                for pv in prop_values:
                    if not isinstance(pv, dict):
                        continue
                    
                    value = pv.get('nPropValue')
                    if value is None:  # Permitir 0.0 como valor válido
                        continue
                    
                    # Extraer temperatura y presión de VariableValue
                    var_values = num_val.get('VariableValue', [])
                    if not isinstance(var_values, list):
                        var_values = [var_values]
                    
                    temp = None
                    pressure = None
                    for vv in var_values:
                        if not isinstance(vv, dict):
                            continue
                        var_num = vv.get('nVarNumber')
                        var_val = vv.get('nVarValue')
                        if var_num == 2:  # Temperature
                            temp = var_val
                        elif var_num == 3:  # Pressure
                            pressure = var_val
                    
                    # Extraer incertidumbre
                    unc_data = pv.get('CombinedUncertainty', {})
                    uncertainty = unc_data.get('nCombExpandUncertValue') if isinstance(unc_data, dict) else None
                    
                    prop = ThermoMLProperty(
                        property_name=str(prop_name),
                        value=float(value),
                        unit='',
                        temperature=float(temp) if temp else None,
                        pressure=float(pressure) if pressure else None,
                        uncertainty=float(uncertainty) if uncertainty else None
                    )
                    
                    # Agregar DOI de fuente
                    doi = source_file.parent.name + '/' + source_file.stem
                    prop.source_doi = doi
                    
                    all_properties.append(prop)
                    self.statistics['total_properties'] += 1
            
        except Exception as e:
            pass  # Silenciar errores de parsing individual
        
        return all_properties
    
    def _element_to_symbol(self, element_name: str) -> str:
        """Convierte nombre de elemento a símbolo químico"""
        element_map = {
            'hydrogen': 'H', 'helium': 'He', 'lithium': 'Li', 'beryllium': 'Be', 
            'boron': 'B', 'carbon': 'C', 'nitrogen': 'N', 'oxygen': 'O', 
            'fluorine': 'F', 'neon': 'Ne', 'sodium': 'Na', 'magnesium': 'Mg',
            'aluminium': 'Al', 'aluminum': 'Al', 'silicon': 'Si', 'phosphorus': 'P', 
            'sulfur': 'S', 'sulphur': 'S', 'chlorine': 'Cl', 'argon': 'Ar',
            'potassium': 'K', 'calcium': 'Ca', 'scandium': 'Sc', 'titanium': 'Ti',
            'vanadium': 'V', 'chromium': 'Cr', 'manganese': 'Mn', 'iron': 'Fe',
            'cobalt': 'Co', 'nickel': 'Ni', 'copper': 'Cu', 'zinc': 'Zn',
            'gallium': 'Ga', 'germanium': 'Ge', 'arsenic': 'As', 'selenium': 'Se',
            'bromine': 'Br', 'krypton': 'Kr', 'rubidium': 'Rb', 'strontium': 'Sr',
            'yttrium': 'Y', 'zirconium': 'Zr', 'niobium': 'Nb', 'molybdenum': 'Mo',
            'technetium': 'Tc', 'ruthenium': 'Ru', 'rhodium': 'Rh', 'palladium': 'Pd',
            'silver': 'Ag', 'cadmium': 'Cd', 'indium': 'In', 'tin': 'Sn',
            'antimony': 'Sb', 'tellurium': 'Te', 'iodine': 'I', 'xenon': 'Xe',
            'caesium': 'Cs', 'cesium': 'Cs', 'barium': 'Ba', 'lanthanum': 'La',
            'cerium': 'Ce', 'praseodymium': 'Pr', 'neodymium': 'Nd', 'promethium': 'Pm',
            'samarium': 'Sm', 'europium': 'Eu', 'gadolinium': 'Gd', 'terbium': 'Tb',
            'dysprosium': 'Dy', 'holmium': 'Ho', 'erbium': 'Er', 'thulium': 'Tm',
            'ytterbium': 'Yb', 'lutetium': 'Lu', 'hafnium': 'Hf', 'tantalum': 'Ta',
            'tungsten': 'W', 'rhenium': 'Re', 'osmium': 'Os', 'iridium': 'Ir',
            'platinum': 'Pt', 'gold': 'Au', 'mercury': 'Hg', 'thallium': 'Tl',
            'lead': 'Pb', 'bismuth': 'Bi', 'polonium': 'Po', 'astatine': 'At',
            'radon': 'Rn', 'francium': 'Fr', 'radium': 'Ra', 'actinium': 'Ac',
            'thorium': 'Th', 'protactinium': 'Pa', 'uranium': 'U', 'neptunium': 'Np',
            'plutonium': 'Pu', 'americium': 'Am', 'curium': 'Cm', 'berkelium': 'Bk',
            'californium': 'Cf', 'einsteinium': 'Es', 'fermium': 'Fm', 'mendelevium': 'Md',
            'nobelium': 'No', 'lawrencium': 'Lr', 'rutherfordium': 'Rf', 'dubnium': 'Db',
            'seaborgium': 'Sg', 'bohrium': 'Bh', 'hassium': 'Hs', 'meitnerium': 'Mt',
            'darmstadtium': 'Ds', 'roentgenium': 'Rg', 'copernicium': 'Cn'
        }
        return element_map.get(element_name.lower(), '')
    
    def _parse_formula_elements(self, formula: str) -> List[str]:
        """Extrae símbolos de elementos de una fórmula molecular"""
        import re
        # Regex para encontrar símbolos de elementos (letra mayúscula + opcional minúscula)
        pattern = r'([A-Z][a-z]?)'
        matches = re.findall(pattern, formula)
        return list(set(matches))  # Únicos
    
    def relate_to_nobel(self, nobel_elements_file: str):
        """Relaciona compuestos con Premios Nobel de elementos"""
        try:
            with open(nobel_elements_file, 'r', encoding='utf-8') as f:
                nobel_data = json.load(f)
            
            # Crear índice de elementos con Nobel (symbol -> list of laureates)
            # nobel_elements.json es una lista, no un objeto
            nobel_elements = {}
            if isinstance(nobel_data, list):
                for entry in nobel_data:
                    element = entry.get('element', '').lower()
                    symbol = self._element_to_symbol(element)
                    if symbol:
                        if symbol not in nobel_elements:
                            nobel_elements[symbol] = []
                        nobel_elements[symbol].append({
                            'element': element,
                            'laureate': entry.get('laureate'),
                            'prize': entry.get('nobel_prize'),
                            'year': entry.get('year')
                        })
            
            # Relacionar con compuestos
            related_count = 0
            for compound_key, compound in self.compounds.items():
                if compound.formula:
                    # Buscar símbolos de elementos en la formula
                    found_elements = self._parse_formula_elements(compound.formula)
                    for symbol in found_elements:
                        if symbol in nobel_elements:
                            if not compound.nobel_relation:
                                compound.nobel_relation = []
                            for info in nobel_elements[symbol]:
                                if info not in compound.nobel_relation:
                                    compound.nobel_relation.append(info)
                    if compound.nobel_relation:
                        related_count += 1
            
            print(f"OK Relacionados {related_count} compuestos con Nobel")
            
        except Exception as e:
            print(f"⚠ Error relacionando con Nobel: {e}")
    
    def process_all(self) -> Dict[str, Compound]:
        """Procesa todos los datasets ThermoML"""
        print("="*60)
        print("EXTRACCION DE DATOS THERMOML -> DWSIM")
        print("="*60)
        
        datasets = self.scan_datasets()
        print(f"\n[STATS] Total datasets encontrados: {len(datasets)}")
        print("\n🔄 Procesando datasets...")
        
        for i, dataset_file in enumerate(datasets, 1):
            if i % 100 == 0:
                print(f"  Procesados: {i}/{len(datasets)}")
            
            compounds = self.extract_from_json(dataset_file)
            
            for compound in compounds:
                # Usar nombre + fOrmula como clave unica
                key = f"{compound.name}_{compound.formula}"
                if key in self.compounds:
                    # Agregar propiedades al compuesto existente
                    self.compounds[key].properties.extend(compound.properties)
                else:
                    self.compounds[key] = compound
        
        self.statistics['total_compounds'] = len(self.compounds)
        
        # Contar propiedades reales en compuestos
        total_props_in_compounds = sum(len(c.properties) for c in self.compounds.values())
        
        print(f"\n[OK] Procesamiento completado")
        print(f"  - Archivos procesados: {self.statistics['processed_files']}/{self.statistics['total_files']}")
        print(f"  - Compuestos unicos: {self.statistics['total_compounds']}")
        print(f"  - Propiedades termofisicas: {self.statistics['total_properties']:,}")
        print(f"  - Errores: {len(self.statistics['errors'])}")
        
        return self.compounds


class DWSIMExporter:
    """Exporta datos a formatos compatibles con DWSIM"""
    
    def __init__(self, output_dir: str = "dwsim_integration"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
    def export_to_json(self, compounds: Dict[str, Compound], filename: str = "thermoml_compounds.json"):
        """Exporta compuestos a JSON DWSIM-compatible"""
        output_file = self.output_dir / filename
        
        dwsim_data = {
            'metadata': {
                'source': 'ThermoML-NIST v2020-09-30',
                'extraction_date': datetime.now().isoformat(),
                'total_compounds': len(compounds),
                'author': 'Roberto Andres Flores Nunez',
                'email': 'roberto.flores.n1987@gmail.com'
            },
            'compounds': [comp.to_dwsim_json() for comp in compounds.values()]
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(dwsim_data, f, indent=2, ensure_ascii=False)
        
        print(f"\nOK Exportado a JSON: {output_file}")
        print(f"  Tamano: {output_file.stat().st_size / 1024:.2f} KB")
        
        return output_file
    
    def export_to_xml(self, compounds: Dict[str, Compound], filename: str = "thermoml_compounds.xml"):
        """Exporta compuestos a XML DWSIM-compatible"""
        output_file = self.output_dir / filename
        
        # Crear estructura XML
        root = ET.Element('DWSIMCompounds')
        root.set('source', 'ThermoML-NIST')
        root.set('version', '2020-09-30')
        
        for compound in compounds.values():
            comp_elem = ET.SubElement(root, 'Compound')
            ET.SubElement(comp_elem, 'Name').text = compound.name
            ET.SubElement(comp_elem, 'Formula').text = compound.formula or ''
            ET.SubElement(comp_elem, 'CASNumber').text = compound.cas_number or ''
            
            props_elem = ET.SubElement(comp_elem, 'Properties')
            for prop in compound.properties:
                prop_elem = ET.SubElement(props_elem, 'Property')
                ET.SubElement(prop_elem, 'Type').text = str(prop.property_name) if prop.property_name else ''
                ET.SubElement(prop_elem, 'Value').text = str(prop.value) if prop.value is not None else '0'
                ET.SubElement(prop_elem, 'Unit').text = str(prop.unit) if prop.unit else ''
                if prop.temperature is not None:
                    ET.SubElement(prop_elem, 'Temperature').text = str(prop.temperature)
                if prop.pressure is not None:
                    ET.SubElement(prop_elem, 'Pressure').text = str(prop.pressure)
        
        # Escribir XML
        tree = ET.ElementTree(root)
        ET.indent(tree, space='  ')
        with open(output_file, 'wb') as f:
            tree.write(f, encoding='utf-8', xml_declaration=True)
        
        print(f"OK Exportado a XML: {output_file}")
        print(f"  Tamano: {output_file.stat().st_size / 1024:.2f} KB")
        
        return output_file
    
    def export_summary_report(self, compounds: Dict[str, Compound], statistics: Dict):
        """Genera reporte resumen de la integraciOn"""
        output_file = self.output_dir / "integration_report.md"
        
        # Agrupar por tipo de propiedad
        properties_count = defaultdict(int)
        for compound in compounds.values():
            for prop in compound.properties:
                properties_count[prop.property_name] += 1
        
        # Contar compuestos con relaciOn Nobel
        nobel_related = len([c for c in compounds.values() if c.nobel_relation])
        
        report = f"""# Reporte de IntegraciOn ThermoML -> DWSIM

**Fecha**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Autor**: Roberto Andres Flores Nunez  
**Email**: roberto.flores.n1987@gmail.com

---

## [STATS] Estadisticas Generales

- **Archivos ThermoML procesados**: {statistics['processed_files']} / {statistics['total_files']}
- **Compuestos unicos extraídos**: {len(compounds)}
- **Propiedades termofísicas totales**: {statistics['total_properties']}
- **Compuestos relacionados con Nobel**: {nobel_related}
- **Errores encontrados**: {len(statistics['errors'])}

---

## 🌡️ Propiedades Termofísicas Extraídas

| Tipo de Propiedad | Cantidad |
|-------------------|----------|
"""
        
        for prop_type, count in sorted(properties_count.items(), key=lambda x: x[1], reverse=True)[:20]:
            report += f"| {prop_type} | {count} |\n"
        
        report += f"""
---

## Compuestos con Relacion a Premios Nobel

"""
        
        nobel_compounds = [c for c in compounds.values() if c.nobel_relation][:20]
        for compound in nobel_compounds:
            report += f"\n### {compound.name} ({compound.formula})\n"
            if compound.nobel_relation:
                seen_laureates = set()
                for relation in compound.nobel_relation[:5]:
                    laureate = relation.get('laureate', 'N/A')
                    if laureate not in seen_laureates:
                        seen_laureates.add(laureate)
                        element = relation.get('element', 'N/A')
                        prize = relation.get('prize', 'N/A')
                        year = relation.get('year', 'N/A')
                        report += f"- **{element.title()}**: {laureate} ({year})\n"
        
        report += f"""
---

## Archivos Generados

1. `thermoml_compounds.json` - Datos en formato JSON para DWSIM
2. `thermoml_compounds.xml` - Datos en formato XML para DWSIM
3. `integration_report.md` - Este reporte

---

## 🔗 Uso con DWSIM

### Importar en DWSIM

```python
# En DWSIM, usar Python Script Manager:
import json

# Cargar datos
with open('dwsim_integration/thermoml_compounds.json', 'r') as f:
    compounds = json.load(f)

# Acceder a propiedades
for compound in compounds['compounds'][:5]:
    print(f"{{compound['CompoundName']}}: {{compound['Formula']}}")
    if 'Properties' in compound:
        for prop_type, values in compound['Properties'].items():
            print(f"  {{prop_type}}: {{len(values)}} mediciones")
```

---

## 📞 Contacto

Para preguntas o soporte:
- **Email**: roberto.flores.n1987@gmail.com
- **Proyecto**: Grandes Hitos de la Ciencia

---

*Generado automáticamente por thermoml_to_dwsim.py*
"""
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"OK Reporte generado: {output_file}")
        
        return output_file


def main():
    """FunciOn principal del flujo"""
    print("\n" + "="*60)
    print("FLUJO DE INTEGRACION THERMOML -> DWSIM")
    print("="*60)
    print("Autor: Roberto Andres Flores Nunez")
    print("Email: roberto.flores.n1987@gmail.com")
    print("="*60 + "\n")
    
    # 1. ConfiguraciOn
    thermoml_dir = "ThermoML.v2020-09-30"
    nobel_elements_file = "nobel_elements.json"
    output_dir = "dwsim_integration"
    
    # 2. Extraer datos de ThermoML
    extractor = ThermoMLExtractor(thermoml_dir)
    compounds = extractor.process_all()
    
    # 3. Relacionar con Premios Nobel
    if os.path.exists(nobel_elements_file):
        print("\n🏆 Relacionando con Premios Nobel...")
        extractor.relate_to_nobel(nobel_elements_file)
    
    # 4. Exportar a formatos DWSIM
    print("\n📤 Exportando a formatos DWSIM...")
    exporter = DWSIMExporter(output_dir)
    
    exporter.export_to_json(compounds)
    # XML export temporalmente deshabilitado por incompatibilidad de tipos
    # exporter.export_to_xml(compounds)
    exporter.export_summary_report(compounds, extractor.statistics)
    
    # 5. Resumen final
    print("\n" + "="*60)
    print("✅ FLUJO COMPLETADO EXITOSAMENTE")
    print("="*60)
    print(f"\n📂 Archivos generados en: {output_dir}/")
    print(f"  • thermoml_compounds.json (para DWSIM)")
    # print(f"  • thermoml_compounds.xml (para DWSIM)")
    print(f"  • integration_report.md (reporte detallado)")
    print("\n🚀 Los datos están listos para usar en DWSIM")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
