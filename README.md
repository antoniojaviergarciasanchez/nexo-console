# NEXO Console · Qartia

**Web pública:** https://qartia-nexo-monitor.antoniojavier-56366.chatgpt.site

La web pública está publicada mediante Sites. Los datos se envían por HTTPS desde un puente en el Mac del propietario: el Mac debe permanecer encendido, conectado y sin suspensión. Red y diagnóstico se actualizan cada 5 segundos; medidas cada 30 segundos. Si el puente se detiene, se muestra la falta de datos recientes. S8 sigue visible con su diagnóstico real. El puente también puede trasladarse a un servidor permanente siguiendo `lab-bridge/README.md`.

Panel de supervisión de una motobomba con sensores triaxiales SICK MPB10, concentrador SIG300 y enlace NExo. Incluye una cámara, esquema interactivo y lecturas X/Y/Z en una pantalla de escritorio.

## Ejecutar

Requiere Python 3.9 o posterior. No necesita instalar paquetes.

```sh
git clone https://github.com/antoniojaviergarciasanchez/nexo-console.git
cd nexo-console
python3 server.py
```

Abrir **http://127.0.0.1:5164/**. En Windows puede utilizarse `py -3 server.py`. En macOS también se puede abrir `Iniciar.command`.

El servidor escucha solo en el equipo local. Cada compañero puede ejecutar su propia copia. El enlace `127.0.0.1` del autor no es accesible desde otro ordenador.

## Datos reales

El proxy Python consulta por defecto `http://212.128.44.207:5163`. El equipo que ejecuta la aplicación necesita acceso de red a ese origen. Puede cambiarse con el botón **Conexión al gateway**; la configuración se guarda en `connection.json`, excluido de Git.

También puede indicarse el origen al arrancar:

```sh
NEXO_UPSTREAM=http://direccion-del-gateway:5163 python3 server.py
```

La vista actual usa esta asociación, editable desde **Configurar sensores**:

| Sensor | Posición representada | Puerto | Histórico |
| --- | --- | --- | --- |
| S6 | Motor, lado libre | 6 | upct-it2-engine |
| S7 | Motor, acoplamiento | 7 | cartagena-engine |
| S8 | Bomba, acoplamiento | 8 | Sin serie disponible |

S8 permanece representado aunque falten medidas o el gateway comunique un fallo. El diagnóstico se muestra tal como lo devuelve el origen; no se generan mediciones simuladas. El estado se consulta cada 5 segundos y las series cada 30 segundos, mientras la pestaña está visible.

La cámara se configura de forma independiente y usa inicialmente `https://qartia.com/cam`. Las posiciones de montaje y las animaciones de conexión son ilustrativas. El panel se ha comprobado sin scroll en 1280 × 720 y 1440 × 900; en móvil los elementos se apilan para mantener la legibilidad.

## Archivos

- `index.html`, `style.css`, `app.js`, `plant.js`: interfaz y esquema.
- `sensor-model.js`: correspondencia entre puertos, diagnóstico y medidas.
- `server.py`, `connection.js`: proxy de lectura y configuración del origen.
- `assets/`: imágenes Qartia y SICK aportadas para este proyecto, más representaciones ilustrativas de motobomba y router.

GitHub aloja el código. GitHub Pages por sí solo no ejecuta el servidor Python ni el proxy necesario para las medidas reales.

## Comprobaciones

```sh
node tests/sensor-model.test.cjs
python3 -m unittest discover -s tests -p 'test_*.py'
```

Los logotipos e imágenes de producto pertenecen a sus titulares. Este repositorio no concede derechos adicionales de reutilización sobre ellos.
