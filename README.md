# NovaTrend

Dashboard de analisis comercial con indicadores de margen, inventario, pronosticos y Novy, el asistente de IA.

## Iniciar en Windows

1. Instala `uv` si no esta disponible y conserva la configuracion del proyecto en `.env`. Usa `.env.example` como referencia, sin compartir claves ni contrasenas.
2. Haz doble clic en **Iniciar_NovaTrend.bat**, ubicado en esta carpeta.
3. Cuando el servidor este listo, abre [NovaTrend](http://127.0.0.1:8000) en tu navegador.

El lanzador abre el programa en la terminal, trabaja desde la carpeta del proyecto y utiliza un entorno `.venv` local. En la primera ejecucion, `uv` puede descargar Python y las dependencias necesarias; requiere conexion a internet. La preparacion de los datos puede tardar unos minutos.

Deja la terminal abierta mientras utilizas NovaTrend. Para detenerlo, pulsa **Ctrl+C**. Si aparece un error, la ventana permanece abierta para poder leerlo. Si el puerto 8000 esta ocupado, cierra la instancia anterior antes de volver a iniciar.

No abras `index.html` directamente: el dashboard necesita el servidor para consultar los datos.

## Inicio desde terminal

Desde esta carpeta:

```powershell
.\Iniciar_NovaTrend.bat
```

Para comprobar las rutas del lanzador y la disponibilidad de `uv`, sin iniciar el servidor ni instalar dependencias:

```powershell
.\Iniciar_NovaTrend.bat --check
```

## Configuracion y datos

Las funciones disponibles dependen de la configuracion de `.env`, de los datos y reportes del proyecto y de las credenciales de los servicios conectados. Consulta [la documentacion de la API](docs/api.md) para mas detalles.