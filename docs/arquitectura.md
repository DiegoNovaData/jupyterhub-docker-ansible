# Arquitectura

## Recorrido de una petición

1. El navegador llega al **proxy** en el puerto `8000`.
2. Si el usuario no ha iniciado sesión, el proxy lo envía al **hub** (`/hub/`), que ejecuta el autenticador.
3. Después de iniciar sesión, el usuario hace clic en **Start My Server**. **DockerSpawner** le pide al daemon de Docker (a través del `/var/run/docker.sock` montado) que cree un contenedor `jupyter-<usuario>` a partir de la imagen de notebooks.
4. El nuevo contenedor se conecta de vuelta a la API del hub en `hub:8081` para registrarse.
5. El hub agrega en el proxy la ruta `/user/<usuario>/` hacia ese contenedor, y el navegador es redirigido allí.

## Red

El hub y todos los contenedores de notebooks comparten una misma red de Docker, `jupyter-net`. Los contenedores se encuentran entre sí por nombre gracias al DNS interno de Docker:

| Configuración | Valor | Por qué |
|---|---|---|
| `c.DockerSpawner.network_name` | `jupyter-net` | Los contenedores de notebooks se unen a la misma red del hub |
| `c.JupyterHub.hub_ip` | `0.0.0.0` | La API del hub escucha en todas las interfaces de su contenedor, no solo en localhost |
| `c.JupyterHub.hub_connect_ip` | `hub` | Nombre del servicio de Compose que usan los notebooks para llegar al hub |

El nombre de la red se fija con `name:` en `docker-compose.yml`. Sin eso, Compose le antepone el nombre de la carpeta del proyecto y el spawner no encontraría la red.

## Almacenamiento

| Dato | Dónde | ¿Persiste? |
|---|---|---|
| Archivos del usuario | Volumen `jupyterhub-user-<usuario>` → `/home/jovyan/work` | Sí |
| Contenedor de notebooks | Se elimina al detenerse (`c.DockerSpawner.remove = True`) | No, a propósito |
| Estado del hub (`jupyterhub.sqlite`, `jupyterhub_cookie_secret`) | Dentro del contenedor del hub | **Todavía no**: volumen pendiente |

`jovyan` es el usuario por defecto en todas las imágenes oficiales de Jupyter Docker Stacks. Las rutas en la configuración del spawner se refieren al interior del contenedor de notebooks, no al servidor.

## Autenticación

| Entorno | Autenticador | Notas |
|---|---|---|
| Desarrollo local | `dummy` + `allow_all` | Cualquier usuario, sin contraseña. Nunca desplegarlo. |
| Portafolio | GitHub OAuth (pendiente) | |
| Producción | GitLab propio con OAuth (pendiente) | Restringido a un grupo de GitLab |

Flujo OAuth: el navegador es redirigido al proveedor, el usuario inicia sesión allí y el proveedor devuelve el navegador a `/hub/oauth_callback` con un código. El hub cambia ese código por el nombre de usuario. JupyterHub nunca guarda contraseñas.

El hub debe poder llegar al proveedor, pero el proveedor nunca se conecta al hub: las redirecciones pasan por el navegador del usuario. Por eso funciona con el hub en una IP interna.

## Consideraciones de seguridad

- Montar `docker.sock` le da al hub control total del daemon de Docker. DockerSpawner lo necesita, y por eso solo el contenedor del hub lo monta.
- Los secretos del cliente OAuth se pasan como variables de entorno y, para el despliegue, se guardan con `ansible-vault`. Nunca se suben al repositorio.
- El stack sirve HTTP plano en una red interna. La terminación TLS queda fuera del alcance del despliegue actual.
