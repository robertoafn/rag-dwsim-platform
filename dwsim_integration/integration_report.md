# Reporte de IntegraciOn ThermoML -> DWSIM

**Fecha**: 2025-12-06 13:25:56  
**Autor**: Roberto Andres Flores Nunez  
**Email**: roberto.flores.n1987@gmail.com

---

## [STATS] Estadisticas Generales

- **Archivos ThermoML procesados**: 11923 / 11923
- **Compuestos unicos extraídos**: 8539
- **Propiedades termofísicas totales**: 2784119
- **Compuestos relacionados con Nobel**: 1140
- **Errores encontrados**: 0

---

## 🌡️ Propiedades Termofísicas Extraídas

| Tipo de Propiedad | Cantidad |
|-------------------|----------|
| Mass density, kg/m3 | 838293 |
| Mole fraction | 365683 |
| Viscosity, Pa*s | 261339 |
| Speed of sound, m/s | 195448 |
| Vapor or sublimation pressure, kPa | 177241 |
| Molar heat capacity at constant pressure, J/K/mol | 164989 |
| Mass fraction | 88818 |
| Refractive index (Na D-line) | 82070 |
| Electrical conductivity, S/m | 73646 |
| Boiling temperature at pressure P, K | 54182 |
| Surface tension liquid-gas, N/m | 47469 |
| Excess molar enthalpy (molar enthalpy of mixing), kJ/mol | 45970 |
| Activity coefficient | 44979 |
| Solid-liquid equilibrium temperature, K | 32184 |
| Thermal conductivity, W/m/K | 25794 |
| Excess molar volume, m3/mol | 17970 |
| Molality, mol/kg | 16349 |
| Refractive index (other wavelength) | 15077 |
| Molar heat capacity at saturation pressure, J/K/mol | 15046 |
| Molar conductivity, S*m2/mol | 13961 |

---

## Compuestos con Relacion a Premios Nobel


### difluoromethane (CH2F2)
- **Fluorine**: Henri Moissan (1906)

### pentafluoroethane (C2HF5)
- **Fluorine**: Henri Moissan (1906)

### 1-butyl-3-methylimidazolium tetrafluoroborate (C8H15BF4N2)
- **Fluorine**: Henri Moissan (1906)

### 1-butyl-3-methylimidazolium hexafluorophosphate (C8H15F6N2P)
- **Fluorine**: Henri Moissan (1906)

### hafnium (Hf)
- **Hafnium**: George de Hevesy (1943)

### 1,1,1-trifluoroethane (C2H3F3)
- **Fluorine**: Henri Moissan (1906)

### trifluoromethane (CHF3)
- **Fluorine**: Henri Moissan (1906)

### hexafluorobenzene (C6F6)
- **Fluorine**: Henri Moissan (1906)

### argon (Ar)
- **Argon**: John Strutt, 3rd Baron Rayleigh (1904)
- **Argon**: William Ramsay (1904)

### 1,1,1,2,3,3,3-heptafluoropropane (C3HF7)
- **Fluorine**: Henri Moissan (1906)

### perfluorohexane (C6F14)
- **Fluorine**: Henri Moissan (1906)

### 1-hexyl-3-methylimidazolium hexafluorophosphate (C10H19F6N2P)
- **Fluorine**: Henri Moissan (1906)

### 1-octyl-3-methylimidazolium hexafluorophosphate (C12H23F6N2P)
- **Fluorine**: Henri Moissan (1906)

### 1,1,1,2,3,3-hexafluoropropane (C3H2F6)
- **Fluorine**: Henri Moissan (1906)

### 1-ethyl-3-methylimidazolium bis((trifluoromethyl)sulfonyl)imide (C8H11F6N3O4S2)
- **Fluorine**: Henri Moissan (1906)

### 1-hexyl-3-methylimidazolium bis[(trifluoromethyl)sulfonyl]imide (C12H19F6N3O4S2)
- **Fluorine**: Henri Moissan (1906)

### 1-decyl-3-methylimidazolium bis(trifluoromethylsulfonyl)amide (C16H27F6N3O4S2)
- **Fluorine**: Henri Moissan (1906)

### 1-hexyl-3-methylimidazolium tetrafluoroborate (C10H19BF4N2)
- **Fluorine**: Henri Moissan (1906)

### chlorodifluoromethane (CHClF2)
- **Fluorine**: Henri Moissan (1906)

### 1-chloro-1,1-difluoroethane (C2H3ClF2)
- **Fluorine**: Henri Moissan (1906)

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
    print(f"{compound['CompoundName']}: {compound['Formula']}")
    if 'Properties' in compound:
        for prop_type, values in compound['Properties'].items():
            print(f"  {prop_type}: {len(values)} mediciones")
```

---

## 📞 Contacto

Para preguntas o soporte:
- **Email**: roberto.flores.n1987@gmail.com
- **Proyecto**: Grandes Hitos de la Ciencia

---

*Generado automáticamente por thermoml_to_dwsim.py*
