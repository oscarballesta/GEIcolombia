from flask import Flask, render_template, jsonify
import pandas as pd
import json

app = Flask(__name__)

# Aquí iría tu código Python original para procesar los datos
# Por simplicidad, asumiremos que ya tienes df_emisiones_final_imputado disponible
"""# Librerias"""
import pandas as pd
import requests
import matplotlib.pyplot as plt


"""# Cargar datos de emisiones, bosques y poblacion"""

# Data principal
BASE_URL = "https://www.datos.gov.co/resource/28sd-dsje.json"
LIMIT = 50000
offset = 0
todos_los_datos = []

# Bosques y cobertura
total_bosque = 'data/uso_del_suelo_2023.xlsx'
df_total_bosque = pd.read_excel(total_bosque, header=6)
print(f"'{total_bosque}' cargado exitosamente. Primeras 5 filas:")
print(df_total_bosque.head())

# poblacion
# Ruta a los archivos de Excel
file_path_2005_2017 = 'data/Departamental-poblacion-2005-2017.xlsx'
file_path_2018_2050 = 'data/Departamental-poblacion-2018-2050.xlsx'

# Cargar el primer archivo
print(f"Cargando {file_path_2005_2017}...")
df_poblacion_2005_2017 = pd.read_excel(file_path_2005_2017, header=11)
print(f"'{file_path_2005_2017}' cargado exitosamente. Primeras 5 filas:")
print(df_poblacion_2005_2017.head())

# Cargar el segundo archivo
print(f"\nCargando {file_path_2018_2050}...")
df_poblacion_2018_2050 = pd.read_excel(file_path_2018_2050, header=11)
print(f"'{file_path_2018_2050}' cargado exitosamente. Primeras 5 filas:")
print(df_poblacion_2018_2050.head())

"""### Crear diccionario data principal"""

#Bucle
while True:

    consulta = f"{BASE_URL}?$limit={LIMIT}&$offset={offset}" # Construye la URL de la consulta con LIMIT y OFFSET
    respuesta = requests.get(consulta)# Realizar la llamada a la API
    datos_actuales = respuesta.json() # Convierte de a una lista de diccionarios

    if not datos_actuales: # Condición de parada
        break # Se detiene el bucle cuando la API ya no devuelve filas

    todos_los_datos.extend(datos_actuales)   # Agrega los datos recibidos a la lista principal
    offset += LIMIT # Prepara el offset para la próxima llamada

print(f"Filas leídas hasta ahora: {len(todos_los_datos)}") #Muestra el progreso

"""### Crear DataFrame Data Principal"""

import pandas as pd

if todos_los_datos:

    df_emisiones = pd.DataFrame(todos_los_datos) # Convertir la lista de diccionarios en un DataFrame de Pandas

    print("✅ DataFrame creado con éxito.")
    print(f"Filas totales: {len(df_emisiones)}")
    print("Primeras 5 filas (cabecera):")
    print(df_emisiones.head())

    # Aquí puedes continuar con los pasos de análisis y agrupación...
    # df_agrupado = df_emisiones.groupby('REGION').agg(...)
else:
    print("La lista 'todos_los_datos' está vacía o no se pudo descargar.")

print(df_emisiones.columns.tolist())

"""### Limpieza y estandarizacion emisiones"""

# Convertir 'ano' a numérico y luego a tipo entero (Int64 para manejar NaNs)
df_emisiones['ano'] = pd.to_numeric(df_emisiones['ano'], errors='coerce').astype('Int64')
# Convertir 'valor_f' a numérico
df_emisiones['valor_f'] = pd.to_numeric(df_emisiones['valor_f'], errors='coerce')

# Definir las columnas que quiero conservar

columnas_analisis_ = [
    'ano',
    'region',
    'contaminante',
    'valor_f',
    'unidad_f',
    'sector_ipcc',
    'categoria',
    'subcategoria1',
    'nivel',
]

df_emisiones = df_emisiones[columnas_analisis_].copy()
df_emisiones.info()

## Hallar valor maximo y minimo de valor f en df emisiones

min_valor_f = df_emisiones['valor_f'].dropna().min()
print(f"El valor mínimo en la columna 'valor_f' de df_emisiones es: {min_valor_f}")

max_positive_valor_f = df_emisiones[df_emisiones['valor_f'] > 0]['valor_f'].max()
print(f"El valor máximo positivo en la columna 'valor_f' de df_emisiones es: {max_positive_valor_f}")

print(f"Filas iniciales en df_emisiones: {len(df_emisiones)}")

df_emisiones= df_emisiones.dropna(subset=['valor_f','ano']).copy() # Se eliminan filas vacias de ano y valor_f

print(f"Filas después de eliminar NaN en 'valor_f' y 'ano': {len(df_emisiones)}")
print("Primeras 5 filas del DataFrame limpio:")
print(df_emisiones.head())

# Convertir valores de 'region' a mayúsculas
df_emisiones.loc[:, 'region'] = df_emisiones['region'].str.upper()

print("Valores únicos de la columna 'region' después de convertir a mayúsculas:")
print(df_emisiones['region'].unique())

df_emisiones.info()

"""## Limpieza y estandarizacion de total bosque"""

print(df_total_bosque['Región'].unique())

regiones_a_filtrar = [
    'Total Región Andina',
    'Total Región Caribe',
    'Total Región Pacífica',
    'Total Región Orinoquía',
    'Total Región Amazonía'
]

df_bosque_regiones = df_total_bosque[df_total_bosque['Región'].isin(regiones_a_filtrar)].copy()
print(f"✅ DataFrame 'df_bosque_regiones' filtrado con {len(df_bosque_regiones)} filas para las 5 regiones objetivo.")

# Renombrar las columnas
df_bosque_regiones = df_bosque_regiones.rename(columns={'Región': 'region', 'Total bosques': 'Ha Bosque'})
print("✅ Columnas renombradas a 'region' y 'Ha Bosque'.")

# Convertir 'Ha Bosque' a numérico
df_bosque_regiones['Ha Bosque'] = pd.to_numeric(df_bosque_regiones['Ha Bosque'], errors='coerce')
print("✅ 'Ha Bosque' convertida a tipo numérico.")

# Aplicar el mapeo para estandarizar los nombres de las regiones
region_mapping_standard = {
    'TOTAL REGIÓN ANDINA': 'ANDINA',
    'Total Región Andina': 'ANDINA',
    'TOTAL REGIÓN CARIBE': 'CARIBE',
    'Total Región Caribe': 'CARIBE',
    'TOTAL REGIÓN ORINOQUIA': 'ORINOQUIA',
    'Total Región Orinoquía': 'ORINOQUIA',
    'TOTAL REGIÓN PACIFICA': 'PACIFICA',
    'Total Región Pacífica': 'PACIFICA',
    'TOTAL REGIÓN AMAZONIA': 'AMAZONIA',
    'Total Región Amazonía': 'AMAZONIA'
}
df_bosque_regiones['region'] = df_bosque_regiones['region'].replace(region_mapping_standard)
print("✅ Nombres de regiones estandarizados.")

# Convertir 'Ha Bosque' a 'Km2 Bosque' y eliminar la columna original
df_bosque_regiones['Km2 Bosque'] = df_bosque_regiones['Ha Bosque'] * 0.01
df_bosque_regiones = df_bosque_regiones.drop(columns=['Ha Bosque'])
print("✅ 'Ha Bosque' convertida a 'Km2 Bosque' y columna original eliminada.")

# Añadir la columna 'ano'
df_bosque_regiones['ano'] = 2023
print("✅ Columna 'ano' añadida con el valor 2023.")

columnas_a_mostrar = ['region', 'Km2 Bosque','ano']

df_bosque_regiones = df_bosque_regiones[columnas_a_mostrar].copy()
print(f"Mostrando solo las columnas {columnas_a_mostrar} de df_bosque_regiones:")
print(df_bosque_regiones[columnas_a_mostrar].head())

"""# Imputacion de region para sumideros"""

##identificar y consolidar los sumideros anuales nacionales
## (`valor_f` negativo y región faltante) de `df_emisiones` para preparar la distribución regional.

print("Identificando y consolidando sumideros nacionales sin región...\n")

# Filtrar df_emisiones para los sumideros (valor_f < 0) y sin región asignada
df_sumideros_sin_region = df_emisiones[(df_emisiones['valor_f'] < 0) & (df_emisiones['region'].isna())].copy()

# Agrupar por año y sumar los valores de 'valor_f' para obtener el total nacional de sumideros por año
df_sumidero_anual = df_sumideros_sin_region.groupby('ano')['valor_f'].sum().reset_index()
df_sumidero_anual = df_sumidero_anual.rename(columns={'valor_f': 'SUMIDERO_NACIONAL_A_DISTRIBUIR'})

print(f"✅ Se han identificado {len(df_sumidero_anual)} registros de sumideros anuales sin región.")
print("Primeras 5 filas de df_sumidero_anual:")
print(df_sumidero_anual.head())
df_sumidero_anual.info()

print("Calculando factores de distribución regional basados en Km2 Bosque...")

# Calcular el área forestal nacional total (suma de Km2 Bosque de todas las regiones)
AREA_FORESTAL_NACIONAL = df_bosque_regiones['Km2 Bosque'].sum()

# Calcular el factor de distribución para cada región
df_bosque_regiones['FACTOR_DISTRIBUCION'] = df_bosque_regiones['Km2 Bosque'] / AREA_FORESTAL_NACIONAL

print(f"✅ Área forestal nacional total calculada: {AREA_FORESTAL_NACIONAL:.4f} Km2.")
print("✅ Factores de distribución regional calculados con éxito.")
print("Primeras 5 filas de df_bosque_regiones con el factor de distribución:")
print(df_bosque_regiones.head())

print("Distribuyendo los sumideros nacionales entre las regiones...")

# Realizar un merge de df_sumidero_anual con df_bosque_regiones
# Esto creará todas las combinaciones posibles de año y región, con sus respectivos factores de distribución
df_distribucion_sumideros = pd.merge(
    df_sumidero_anual,
    df_bosque_regiones[['region', 'FACTOR_DISTRIBUCION']],
    how='cross'
)

# Calcular la remoción imputada para cada región y año
df_distribucion_sumideros['REMOCION_IMPUTADA'] = \
    df_distribucion_sumideros['SUMIDERO_NACIONAL_A_DISTRIBUIR'] * df_distribucion_sumideros['FACTOR_DISTRIBUCION']

# Seleccionar y renombrar las columnas finales para el DataFrame de remociones imputadas
df_remociones_imputadas = df_distribucion_sumideros[[
    'ano',
    'region',
    'REMOCION_IMPUTADA'
]].copy()

# Añadir columnas adicionales para que coincidan con la estructura de df_emisiones si es necesario
df_remociones_imputadas['contaminante'] = 'CO2'
df_remociones_imputadas['unidad_f'] = 'Gg CO2'
df_remociones_imputadas['sector_ipcc'] = 'LULUCF'
df_remociones_imputadas['categoria'] = '4. Uso de la tierra, cambio de uso de la tierra y silvicultura'
df_remociones_imputadas['subcategoria1'] = 'Sumidero imputado'
df_remociones_imputadas['nivel'] = 'Nacional distribuido'

print("✅ Sumideros nacionales distribuidos regionalmente con éxito.")
print(f"Filas totales en df_remociones_imputadas: {len(df_remociones_imputadas)}")
print("Primeras 5 filas de df_remociones_imputadas:")
print(df_remociones_imputadas.head())
df_remociones_imputadas.info()

print("Preparando 'df_remociones_imputadas' para combinar...")
# Renombrar la columna 'REMOCION_IMPUTADA' a 'valor_f' para que coincida con df_emisiones
df_remociones_imputadas = df_remociones_imputadas.rename(columns={'REMOCION_IMPUTADA': 'valor_f'})

print("Filtrando 'df_emisiones' para excluir los sumideros nacionales sin región que ya fueron distribuidos...")
# Identificar las filas originales en df_emisiones que son sumideros y no tienen región asignada
# Estas son las filas que se utilizaron para crear df_sumidero_anual
df_emisiones_filtrado = df_emisiones[
    ~((df_emisiones['valor_f'] < 0) & (df_emisiones['region'].isna()))
].copy()

print("Concatenando df_emisiones_filtrado con df_remociones_imputadas...")
# Concatenar los DataFrames
df_emisiones_final_imputado = pd.concat([df_emisiones_filtrado, df_remociones_imputadas], ignore_index=True)

print("✅ Imputación de valores de región para sumideros completada.")
print(f"Filas totales en df_emisiones_final_imputado: {len(df_emisiones_final_imputado)}")
print("Primeras 5 filas del DataFrame final con las imputaciones:")
print(df_emisiones_final_imputado.head())
df_emisiones_final_imputado.info()

print("Valores únicos de la columna 'region' en df_emisiones_final_imputado:")
print(df_emisiones_final_imputado['region'].unique())

import numpy as np

# Crear un diccionario de mapeo para estandarizar los nombres de las regiones
region_standardization_map = {
    'MAGDALENA': 'CARIBE',
    'BOGOTA': 'ANDINA',
    'VALLE DEL CAUCA': 'PACIFICA',
    'SANTANDER': 'ANDINA',
    'ANTIOQUIA': 'ANDINA',
    'ANDES': 'ANDINA',
    'COLOMBIA': None  # Convertir 'COLOMBIA' a None (que pandas trata como NaN para objetos)
}

print("Valores únicos de la columna 'region' antes de la estandarización:")
print(df_emisiones_final_imputado['region'].unique())

# Aplicar el mapeo a la columna 'region' de df_emisiones_final_imputado
# Los valores que ya son una de las cinco regiones principales no se alterarán si no están en el diccionario
df_emisiones_final_imputado['region'] = df_emisiones_final_imputado['region'].replace(region_standardization_map)

# Definir el conjunto de regiones válidas y estandarizadas
valid_regions = {'ANDINA', 'CARIBE', 'PACIFICA', 'ORINOQUIA', 'AMAZONIA'}

# Convertir cualquier valor en 'region' que no esté en valid_regions (o sea None/NaN) a NaN
df_emisiones_final_imputado['region'] = df_emisiones_final_imputado['region'].apply(
    lambda x: x if x in valid_regions else np.nan if pd.isna(x) else np.nan
)

print("✅ Columna 'region' estandarizada con éxito.")
print("Valores únicos de la columna 'region' después de la estandarización final:")
print(df_emisiones_final_imputado['region'].unique())
print(df_emisiones_final_imputado.head())

df_emisiones_final_imputado.info()

"""# Limpieza y estandarizacion de poblacion por región"""

# Definir un diccionario de mapeo de departamentos a regiones
region_mapping = {
    'Amazonas': 'AMAZONIA',
    'Antioquia': 'ANDINA',
    'Arauca': 'ORINOQUIA',
    'Atlántico': 'CARIBE',
    'Bolívar': 'CARIBE',
    'Boyacá': 'ANDINA',
    'Caldas': 'ANDINA',
    'Caquetá': 'AMAZONIA',
    'Casanare': 'ORINOQUIA',
    'Cauca': 'PACIFICA',
    'Cesar': 'CARIBE',
    'Chocó': 'PACIFICA',
    'Córdoba': 'CARIBE',
    'Cundinamarca': 'ANDINA',
    'Guainía': 'AMAZONIA',
    'Guaviare': 'AMAZONIA',
    'Huila': 'ANDINA',
    'La Guajira': 'CARIBE',
    'Magdalena': 'CARIBE',
    'Meta': 'ORINOQUIA',
    'Nariño': 'PACIFICA',
    'Norte de Santander': 'ANDINA',
    'Putumayo': 'AMAZONIA',
    'Quindío': 'ANDINA',
    'Risaralda': 'ANDINA',
    'San Andrés y Providencia': 'CARIBE',
    'Santander': 'ANDINA',
    'Sucre': 'CARIBE',
    'Tolima': 'ANDINA',
    'Valle del Cauca': 'PACIFICA',
    'Vaupés': 'AMAZONIA',
    'Vichada': 'ORINOQUIA',
    'Bogotá D.C.': 'ANDINA'
}

# Añadir la columna 'region' a df_poblacion_2005_2017
df_poblacion_2005_2017['region'] = df_poblacion_2005_2017['DPNOM'].map(region_mapping)

# Añadir la columna 'region' a df_poblacion_2018_2050 (primero limpiar DPNOM si es necesario)
# Asegurarse de que DPNOM en df_poblacion_2018_2050 sea string y sin espacios extra, etc.
# Es importante asegurarse de que df_poblacion_2018_2050 no esté vacío antes de intentar acceder a 'DPNOM'
if not df_poblacion_2018_2050.empty and 'DPNOM' in df_poblacion_2018_2050.columns:
    df_poblacion_2018_2050['DPNOM'] = df_poblacion_2018_2050['DPNOM'].astype(str).str.strip()
    df_poblacion_2018_2050['region'] = df_poblacion_2018_2050['DPNOM'].map(region_mapping)
else:
    print("Advertencia: df_poblacion_2018_2050 está vacío o no contiene 'DPNOM'. No se pudo añadir la columna 'region'.")

print("DataFrames de poblacion actualizados con la nueva columna 'region'.")

print("\nPrimeras 5 filas de df_poblacion_2005_2017 con la nueva columna 'region':")
print(df_poblacion_2005_2017.head())

print("\nPrimeras 5 filas de df_poblacion_2018_2050 con la nueva columna 'region':")
# Solo mostrar si el DataFrame no está vacío
if not df_poblacion_2018_2050.empty:
    print(df_poblacion_2018_2050.head())
else:
    print("df_poblacion_2018_2050 está vacío, no se pueden mostrar las primeras filas.")

import numpy as np
import pandas as pd

# Crear un diccionario de mapeo para estandarizar los nombres de las regiones
region_standardization_map = {
    'MAGDALENA': 'CARIBE',
    'BOGOTA': 'ANDINA',
    'VALLE DEL CAUCA': 'PACIFICA',
    'SANTANDER': 'ANDINA',
    'ANTIOQUIA': 'ANDINA',
    'ANDES': 'ANDINA',
    'COLOMBIA': None  # Convertir 'COLOMBIA' a None inicialmente
}

print("Valores únicos de la columna 'region' antes de la estandarización:")
print(df_emisiones_final_imputado['region'].unique())

# Aplicar el mapeo a la columna 'region' de df_emisiones_final_imputado
# Los valores que ya son una de las cinco regiones principales no se alterarán si no están en el diccionario
df_emisiones_final_imputado['region'] = df_emisiones_final_imputado['region'].replace(region_standardization_map)

# Reemplazar explícitamente los valores None (que provienen del mapeo) con np.nan
df_emisiones_final_imputado['region'] = df_emisiones_final_imputado['region'].replace({None: np.nan})

# Definir el conjunto de regiones válidas y estandarizadas
valid_regions = {'ANDINA', 'CARIBE', 'PACIFICA', 'ORINOQUIA', 'AMAZONIA'}

# Convertir cualquier valor en 'region' que no esté en valid_regions a np.nan
df_emisiones_final_imputado['region'] = df_emisiones_final_imputado['region'].apply(
    lambda x: x if x in valid_regions else np.nan
)

print("✅ Columna 'region' estandarizada con éxito.")
print("Valores únicos de la columna 'region' después de la estandarización final:")
print(df_emisiones_final_imputado['region'].unique())
print(df_emisiones_final_imputado.head())

df_emisiones_final_imputado.info()

# Unir los dos DataFrames
# Estandarizar los nombres de las columnas de poblacion antes de concatenar
df_poblacion_2005_2017_temp = df_poblacion_2005_2017.rename(columns={'poblacion': 'poblacion'})
df_poblacion_2018_2050_temp = df_poblacion_2018_2050

df_poblacion_combinado = pd.concat([
    df_poblacion_2005_2017_temp[['ano', 'DPNOM', 'ÁREA GEOGRÁFICA', 'poblacion', 'region']],
    df_poblacion_2018_2050_temp[['ano', 'DPNOM', 'ÁREA GEOGRÁFICA', 'poblacion', 'region']]
], ignore_index=True)

print("✅ DataFrames combinados con éxito.")
print(f"Filas totales en el DataFrame combinado: {len(df_poblacion_combinado)}")
print(df_poblacion_combinado.head())

# Filtrar el DataFrame combinado para mantener solo las filas donde 'ÁREA GEOGRÁFICA' es 'Total'
df_poblacion_total = df_poblacion_combinado[df_poblacion_combinado['ÁREA GEOGRÁFICA'] == 'Total'].copy()

print("✅ DataFrame filtrado por 'ÁREA GEOGRÁFICA' = 'Total' con éxito.")
print(f"Filas totales en el DataFrame filtrado: {len(df_poblacion_total)}")
print("Primeras 10 filas del DataFrame filtrado:")
print(df_poblacion_total.head())

print("Convirtiendo 'ano' y 'poblacion' a tipos numéricos en df_poblacion_total...")

df_poblacion_total['ano'] = pd.to_numeric(df_poblacion_total['ano'], errors='coerce').astype('Int64')
df_poblacion_total['poblacion'] = pd.to_numeric(df_poblacion_total['poblacion'], errors='coerce').astype('Int64')

print("Agrupando df_poblacion_total por región y año y sumando la poblacion...")
df_poblacion_agrupado = df_poblacion_total.groupby(['region', 'ano'])['poblacion'].sum().reset_index()

print("✅ DataFrame de poblacion agrupado por región y año creado con éxito.")
print(f"Filas totales en el DataFrame agrupado: {len(df_poblacion_agrupado)}")
print("Primeras 5 filas del DataFrame agrupado:")
print(df_poblacion_agrupado.head())

"""## NORMALIZACION ❤"""

print("Combinando df_emisiones_final_imputado y df_poblacion_agrupado...")

# Renombrar df_analisis_2005_2024 a df_emisiones_filtrado para mayor claridad en el mensaje
df_combined = pd.merge(df_emisiones_final_imputado, df_poblacion_agrupado, on=['region', 'ano'], how='left')

print("✅ DataFrame combinado 'df_combined' creado con éxito.")
print(f"Filas totales en el DataFrame combinado: {len(df_combined)}")
print("Primeras 5 filas del DataFrame combinado:")
print(df_combined.head())

df_combined.info()

print("Calculando 'valor_f_normalizado' (emisiones per cápita) en df_combined...")

df_combined['valor_f_normalizado'] = df_combined['valor_f'] / df_combined['poblacion']

print("✅ Columna 'valor_f_normalizado' calculada con éxito.")
print("Primeras 5 filas del DataFrame combinado con la nueva columna:")
print(df_combined.head())
##aqui finaliza el codigo original

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/api/emisiones')
def api_emisiones():
    # Esta función debería cargar y devolver los datos de df_emisiones_final_imputado
    df_combined
   
    try:
        # Aquí iría tu código para cargar los datos reales
        # datos_emisiones = df_emisiones_final_imputado.to_dict('records')
        datos_emisiones = df_combined.to_dict('records')
        
        return jsonify(datos_emisiones)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)