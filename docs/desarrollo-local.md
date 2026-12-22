# Desarrollo local

## Requisitos

- Docker Engine con Compose v2 (`docker compose version`)
- Unos 6 GB libres en disco para la imagen de notebooks

## Ejecutar

```bash
docker pull quay.io/jupyter/scipy-notebook
docker compose config          # valida el archivo compose
docker compose up --build
```

Abre <http://localhost:8000>. En WSL, `localhost` se comparte con el navegador de Windows.

1. Inicia sesión con cualquier nombre de usuario, por ejemplo `alice`. La contraseña puede ir vacía.
2. Haz clic en **Start My Server**. El primer arranque puede tardar unos segundos.
3. JupyterLab abre en `work/`, que es la carpeta persistente.

## Verificar

```bash
docker ps --format '{{.Names}}'     # jupyterhub, jupyter-alice
docker volume ls | grep user        # jupyterhub-user-alice
```

Prueba de persistencia: crea un archivo en `work/`, ejecuta `docker compose down` y `docker compose up`, vuelve a iniciar sesión y confirma que el archivo sigue ahí.

## Detener y limpiar

```bash
docker compose down                                   # detiene el hub
docker rm -f $(docker ps -q --filter name=jupyter-)   # detiene los contenedores de usuario que sigan corriendo
docker volume rm jupyterhub-user-alice                # borra los archivos de un usuario (irreversible)
```

## Solución de problemas

| Síntoma | Causa | Solución |
|---|---|---|
| `empty compose file` | `docker-compose.yml` está vacío | Escribir las secciones `services` y `networks` |
| `FROM requires either one or three arguments` | Espacio en el tag de la imagen (`jupyterhub: 5.5`) | Sin espacios: `jupyterhub:5.5` |
| `manifest unknown` al construir | El tag de la imagen no existe | Elegir un tag existente en quay.io |
| El notebook no arranca y no llega al hub | `hub_connect_ip` no coincide con el nombre del servicio de Compose | Usar el nombre del servicio (`hub`) |
| `network ... not found` al crear el notebook | `network_name` es distinto al nombre real de la red | Fijar el nombre con `name:` en el compose y usar el mismo valor |
| Se pierden los archivos al reiniciar | El destino del volumen es una ruta del servidor, no del contenedor | Montar en `/home/jovyan/work`, igual que `notebook_dir` |
| Los usuarios pierden la sesión tras `down`/`up` | El estado del hub todavía no persiste | Pendiente: volumen para los datos de `/srv/jupyterhub` |
