# JupyterHub con Docker + Ansible

JupyterHub multiusuario para un equipo de datos pequeño (~6 usuarios), empaquetado con Docker y desplegado en un servidor Linux con Ansible.

Cada usuario tiene su propio **contenedor de notebooks aislado** con **almacenamiento persistente**. El inicio de sesión se delega a un proveedor OAuth: GitHub en la versión de portafolio y un GitLab propio en producción. El despliegue es un solo playbook de Ansible, idempotente, que se ejecuta desde la máquina del operador.

## Arquitectura

```mermaid
flowchart LR
    U[Navegador del usuario] -->|:8000| P

    subgraph Server["Servidor Linux (Docker)"]
        subgraph Hub["contenedor jupyterhub"]
            P[configurable-http-proxy]
            H[Hub + DockerSpawner]
        end
        N1[jupyter-alice]
        N2[jupyter-bob]
        V1[(jupyterhub-user-alice)]
        V2[(jupyterhub-user-bob)]
    end

    P --> H
    P --> N1
    P --> N2
    H -->|docker.sock| N1
    H -->|docker.sock| N2
    N1 --- V1
    N2 --- V2
    H -.->|OAuth| IdP[GitHub / GitLab]
    Ops[Operador: Ansible] -.->|SSH| Server
```

| Componente | Función |
|---|---|
| **Hub** | Autentica a los usuarios e inicia o detiene sus servidores de notebooks |
| **DockerSpawner** | Crea un contenedor `jupyter-<usuario>` por usuario a través del socket de Docker |
| **Proxy** | Punto de entrada único en el puerto `8000`; dirige a cada usuario a su propio contenedor |
| **Volúmenes de usuario** | `jupyterhub-user-<usuario>` montado en `/home/jovyan/work`; sobrevive a los reinicios del contenedor |
| **Ansible** | Instala Docker en el servidor y despliega el stack (pendiente) |

Más detalle en [docs/arquitectura.md](docs/arquitectura.md).

## Inicio rápido (local)

Requisitos: Docker con Compose v2.

```bash
docker pull quay.io/jupyter/scipy-notebook   # imagen de notebooks, ~1.5 GB comprimida
docker compose up --build
```

Abre <http://localhost:8000> e inicia sesión con cualquier nombre de usuario (en modo local se usa un autenticador de prueba sin contraseña). Luego haz clic en **Start My Server**.

Guía completa y solución de problemas: [docs/desarrollo-local.md](docs/desarrollo-local.md).

## Estructura del proyecto

```
.
├── docker/
│   └── hub/
│       ├── Dockerfile              # JupyterHub + dockerspawner + oauthenticator
│       └── jupyterhub_config.py    # spawner, red, volúmenes, autenticación
├── ansible/                        # despliegue (pendiente)
├── docs/
├── docker-compose.yml
└── README.md
```

## Hoja de ruta

- [x] JupyterHub corriendo en local con DockerSpawner
- [x] Volúmenes persistentes por usuario
- [ ] Inicio de sesión OAuth (GitHub)
- [ ] Persistir el estado del hub (`jupyterhub.sqlite`, cookie secret)
- [ ] Ansible: inventario y servidor de pruebas (contenedor CentOS 7 con SSH)
- [ ] Rol de Ansible `docker`
- [ ] Rol de Ansible `jupyterhub`
- [ ] Secretos con `ansible-vault`
- [ ] Endurecimiento de firewall / SELinux
- [ ] Respaldos de los volúmenes de usuario

## Notas sobre la plataforma destino

El servidor de producción usa **CentOS 7**, que llegó al fin de su soporte en junio de 2024. El despliegue lo tiene en cuenta:

- los repositorios de yum apuntan a `vault.centos.org`
- el nodo de control usa **ansible-core 2.16**, la última versión compatible con el Python 3.6 del servidor
- Docker CE queda fijado en la última versión publicada para EL7
- los volúmenes se etiquetan para **SELinux** y el puerto se abre en **firewalld**

Se recomienda migrar a una distribución con soporte (Rocky Linux o AlmaLinux 9); los roles están escritos para que esa migración sea pequeña.
