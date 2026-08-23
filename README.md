# Caracterización de una fuente de datos de movilidad urbana

**Actividad evaluativa 1 - Caracterización de fuentes y tipos de datos**

| | |
|---|---|
| **Estudiante** | Jairo Alonso Osorio Cruz |
| **Programa** | Ingeniería de Software, Facultad de Ingeniería |
| **Asignatura** | Ciencia de Datos II |
| **Unidad** | 1 - Fundamentos aplicados y fuentes de datos |
| **Institución** | Universidad de Cartagena |
| **Fecha** | 22 de agosto de 2026 |

---

## De qué trata

Este repositorio contiene el análisis exploratorio y descriptivo de una fuente de datos abierta del
ámbito de la **movilidad urbana**: el registro horario de uso del sistema público de bicicletas
compartidas Capital Bikeshare, de Washington D.C., durante 2011 y 2012.

El objetivo no es predecir ni depurar, sino **comprender el dato antes de transformarlo**: de dónde
viene, cómo está estructurado, qué mide cada variable, qué papel juega en el problema planteado y
qué defectos arrastra.

**El entregable principal es el informe en PDF.** El código de este repositorio existe para producir
las cifras que lo sustentan, no para reemplazarlo.

## Objetivos

**General.** Caracterizar una fuente de datos abierta de movilidad urbana: su procedencia, su
estructura, la naturaleza de sus variables y sus riesgos iniciales de calidad, sin aplicar
transformación alguna sobre el dato.

**Específicos.**

1. Documentar la trazabilidad de la fuente y formular una problemática respondible con sus variables
   reales.
2. Describir la fuente con cifras obtenidas por código y clasificarla por naturaleza relacional y
   grado de estructuración.
3. Elaborar un diccionario de datos reproducible que documente todas las variables.
4. Clasificar cada variable por naturaleza estadística y por rol analítico.
5. Diagnosticar los riesgos de calidad y las consideraciones éticas, sin corregirlos.
6. Valorar la pertinencia del conjunto para las actividades siguientes y para el trabajo de fin de
   carrera.

## El conjunto de datos

| Campo | Valor |
|---|---|
| **Nombre** | Bike Sharing Dataset |
| **Custodio** | UCI Machine Learning Repository |
| **Donante** | Hadi Fanaee-T, Universidade do Porto (2013) |
| **Fuente primaria** | Capital Bikeshare (préstamos) y freemeteo.com (meteorología) |
| **URL** | https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset |
| **DOI** | 10.24432/C5W894 |
| **Consultado** | 22 de agosto de 2026 |
| **Licencia** | CC BY 4.0, con cita obligatoria a Fanaee-T y Gama (2013) según su documentación |
| **Archivo de trabajo** | `data/raw/hour.csv` - 17.379 registros x 17 variables |
| **Periodo** | 2011-01-01 a 2012-12-31 |
| **Unidad de observación** | Una hora de un día concreto, para el sistema completo |

Los archivos de `data/raw/` están en **modo de sólo lectura** (`chmod 444`) y su SHA-256 se verifica
en cada ejecución contra el hash registrado al descargarlos. El original nunca se modifica.

## Alcance: lo que este trabajo no hace

Es una restricción del ejercicio, no una omisión:

- **Sin limpieza.** No se imputan nulos, no se eliminan duplicados, no se corrigen formatos y no se
  tratan valores extremos. Los riesgos se identifican y se documentan; corregirlos corresponde a
  actividades posteriores.
- **Sin modelado.** Nada de scikit-learn, partición de datos, codificación, escalamiento,
  agrupamiento ni métricas de modelo.
- **Sin transformar el conjunto.** Sólo se describe y se diagnostica.

## Hallazgos principales

El conjunto está limpio en apariencia -cero nulos en 295.443 celdas y cero duplicados- y aun así
arrastra cuatro defectos que ninguna comprobación automática detecta:

1. **165 horas ausentes que no son dato perdido.** Si la serie fuera completa habría 17.544 registros
   y hay 17.379. No son celdas vacías: son filas que no se escribieron. Ninguna fila registra
   demanda cero, y los totales diarios cuadran en los 731 días, así que la ausencia *significa* cero.
   El 22 % de esas ausencias corresponde al paso del huracán Sandy, el 29 y 30 de octubre de 2012.
2. **`season` mal etiquetado en su propia documentación.** El archivo oficial declara `1: primavera`,
   pero ese código cubre de diciembre a marzo, que es invierno. Las cuatro etiquetas están
   desplazadas una posición.
3. **Dos valores centinela encubiertos.** `hum` vale 0 en 22 filas, todas del mismo día y con lluvia
   declarada, lo que es físicamente imposible. `windspeed` vale 0 en el 12,54 % del archivo, y en la
   escala original los valores saltan de 0 a 6 sin que los intermedios aparezcan jamás: ese cero no
   es calma, es el suelo del instrumento.
4. **Los valores extremos son la señal, no el ruido.** El 86 % de los 505 registros que superan la
   valla intercuartílica cae en las horas de entrada y salida del trabajo. Eliminarlos dejaría un
   sistema imaginario sin horas punta.

## Estructura del repositorio

```
.
├── data/raw/                 # conjunto original, sin modificar (sólo lectura)
│   ├── hour.csv              #   17.379 x 17 - archivo de trabajo
│   ├── day.csv               #   731 x 16 - agregación diaria
│   └── Readme.txt            #   documentación oficial de la fuente
├── notebooks/
│   └── exploracion_inicial.ipynb   # vista exploratoria, ejecutada
├── src/
│   ├── cargar_datos.py             # carga y verificación de integridad
│   ├── perfilado.py                # descripción de la fuente
│   ├── generar_diccionario.py      # diccionario de datos, con validación
│   ├── clasificar_variables.py     # clasificación por naturaleza y por rol
│   ├── riesgos_calidad.py          # diagnóstico de los seis riesgos
│   ├── checklist.py                # control de calidad del paquete
│   └── exportar_pdf.py             # exportación del informe a PDF
├── entregables/
│   ├── informe_actividad_1_cdii.pdf     # ENTREGABLE PRINCIPAL
│   └── anexo_exploracion_inicial.ipynb  # anexo de evidencia
├── requirements.txt
└── README.md
```

## Cómo ejecutarlo

```bash
# 1. Activar el entorno virtual (Python 3.14)
source .venv/bin/activate

# 2. Instalar dependencias, si se clona desde cero
python -m pip install -r requirements.txt

# 3. Perfilado de la fuente: los siete elementos de la caracterización
python src/perfilado.py

# 4. Diccionario de datos -> entregables/*.csv y *.md
python src/generar_diccionario.py

# 5. Clasificación de variables por naturaleza y por rol
python src/clasificar_variables.py

# 6. Diagnóstico de los seis riesgos de calidad y ética
python src/riesgos_calidad.py

# 7. Control de calidad del paquete completo
python src/checklist.py

# 8. Exportar el informe a PDF
python src/exportar_pdf.py

# Notebook de exploración
jupyter lab notebooks/exploracion_inicial.ipynb
```

En PyCharm, el intérprete del proyecto debe apuntar a `.venv/bin/python`.

## Reproducibilidad

- **Ninguna cifra del informe está escrita a mano.** Todas provienen de ejecutar código sobre el
  archivo real; donde un dato no pudo obtenerse, se dice explícitamente.
- **El diccionario se genera, no se redacta.** `generar_diccionario.py` valida que la tabla tenga una
  fila por variable y ninguna celda vacía, y aborta si no se cumple.
- **El paquete se autoverifica.** `checklist.py` comprueba los ocho requisitos de la entrega, incluida
  la ausencia de limpieza, contrastando los SHA-256 y rastreando llamadas prohibidas en el código.

## Dependencias

| Paquete | Versión |
|---|---|
| pandas | 3.0.5 |
| numpy | 2.5.2 |
| jupyter | 1.1.1 |
| matplotlib | 3.11.1 |

La exportación a PDF no añade dependencias: usa `mistune`, que ya llega con `nbconvert`, y Google
Chrome en modo headless.

## Referencias

Fanaee-T, H. (2013). *Bike sharing dataset* [Conjunto de datos]. UCI Machine Learning Repository.
https://doi.org/10.24432/C5W894 (Recuperado el 22 de agosto de 2026)

Fanaee-T, H., & Gama, J. (2013). Event labeling combining ensemble detectors and background
knowledge. *Progress in Artificial Intelligence*, *2*(2-3), 113-127.
https://doi.org/10.1007/s13748-013-0040-3

The pandas development team. (s. f.). *pandas* (Versión 3.0.5) [Software]. https://pandas.pydata.org

Universidad de Cartagena. (s. f.). *Módulo 1: Fundamentos aplicados y fuentes de datos*
[Material del curso]. Ciencia de Datos II.
