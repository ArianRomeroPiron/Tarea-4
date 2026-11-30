# Tarea 4: Pruebas Automatizadas con Selenium

Proyecto individual para la Tarea 4 (ITLA — Auditoría Informática). Automatiza
con **Selenium + Python** las pruebas de una aplicación web de inventario
(login + CRUD de productos) construida con **Flask**.

## Estructura

```
app/        Aplicación base: Flask + SQLite, login y CRUD de productos
pages/      Page Objects de Selenium (LoginPage, ProductosPage, FormularioProductoPage)
tests/      15 pruebas con pytest/Selenium (5 historias x 3 tipos de prueba)
reporte/    Reporte HTML de ejecución + capturas automáticas por escenario
```

## Historias de usuario cubiertas

| # | Historia | Camino feliz | Prueba negativa | Prueba de límites |
|---|----------|:---:|:---:|:---:|
| HU-01 | Inicio de sesión | ✅ | ✅ | ✅ |
| HU-02 | Crear producto | ✅ | ✅ | ✅ |
| HU-03 | Listar productos | ✅ | ✅ | ✅ |
| HU-04 | Actualizar producto | ✅ | ✅ | ✅ |
| HU-05 | Eliminar producto | ✅ | ✅ | ✅ |

Criterios de aceptación y rechazo de cada historia: ver el tablero de Jira/Azure
DevOps del proyecto (enlace en la entrega).

## Cómo correrlo

```bash
python3 -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Ejecutar la app manualmente (opcional, para verla en el navegador):
cd app && python app.py          # http://127.0.0.1:5000  (usuario: admin / clave: admin123)

# Ejecutar toda la suite de pruebas y generar el reporte HTML:
python -m pytest tests/ -v --html=reporte/reporte_pruebas.html --self-contained-html
```

Las pruebas levantan su propia instancia de la app (en un puerto libre y con
una base de datos de prueba separada), así que no es necesario arrancar la
app manualmente para correr los tests.

Requiere Google Chrome instalado. El `chromedriver` compatible se instala
solo como parte de `requirements.txt` (paquete `chromedriver-py`).

## Credenciales de prueba

- Usuario: `admin`
- Contraseña: `admin123`

## Reglas de validación de la app (usadas en las pruebas de límites)

- Nombre: obligatorio, máximo 50 caracteres.
- Precio: numérico, entre 0.01 y 1,000,000.
- Stock: entero, entre 0 y 10,000.
