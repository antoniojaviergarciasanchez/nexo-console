# Puente permanente del laboratorio

Instalar en un servidor del laboratorio con Docker Compose, acceso HTTP al gateway y salida HTTPS (443). No necesita puertos entrantes ni depende del Mac.

1. Clonar el repositorio y entrar en `lab-bridge`.
2. Copiar `.env.example` a `.env` y sustituir `NEXO_INGEST_TOKEN` por la clave entregada de forma privada. No publicar ni añadir la clave a Git.
3. Ejecutar:

```sh
chmod 600 .env
docker compose up -d --build
docker compose logs --tail=20 -f
```

La clave ya provisionada para este sitio se entrega fuera del repositorio. La configuración no es funcional con el valor de ejemplo. Asegurar que Docker arranque con el servidor; `restart: unless-stopped` reinicia el puente después de un reinicio de Docker.

Comprobar el enlace público y `/api/relay-status`. Debe indicar `connected: true`. Red y diagnóstico se envían cada 5 segundos; medidas e histórico de una hora cada 30 segundos. Si el gateway falla se publica la ausencia de datos, no se mantienen lecturas como si fueran actuales. El sitio rechaza estado de red con más de 20 segundos y series con más de 90 segundos desde la recepción. Los tiempos originales de las medidas también se conservan.

Solo se publican las rutas de red, concentradores, catálogo y series de S6/S7. S8 sigue visible con el diagnóstico del concentrador; no se le atribuyen medidas ajenas. El espectro y otros periodos históricos no se retransmiten por este puente.

Para detenerlo: `docker compose down`. Para actualizarlo: `git pull` y `docker compose up -d --build`.

## Ejecutar en el Mac

La copia local del propietario tiene `.env` provisionado (excluido de Git, permisos 600). Abrir `Iniciar-puente.command` o ejecutar `python3 start.py` desde esta carpeta. Mantener el proceso abierto y el Mac encendido, con red y sin suspensión. Detener con Ctrl+C. El proceso iniciado por el asistente no se instala como servicio de inicio automático; si se cierra, volver a abrir el lanzador. No ejecutar dos instancias a la vez.
