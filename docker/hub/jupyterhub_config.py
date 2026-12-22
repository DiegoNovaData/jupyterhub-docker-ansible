c = get_config()  # noqa: F821  (JupyterHub injects this)

# One container per user
c.JupyterHub.spawner_class = "dockerspawner.DockerSpawner"
c.DockerSpawner.image = "quay.io/jupyter/scipy-notebook"
c.DockerSpawner.network_name = "jupyter-net"

# How user containers find the hub
c.JupyterHub.hub_ip = "0.0.0.0"
c.JupyterHub.hub_connect_ip = "hub"

# Persistent storage per use
c.DockerSpawner.notebook_dir = "/home/jovyan/work"
c.DockerSpawner.volumes = {"jupyterhub-user-{username}": "/home/jovyan/work"}
c.DockerSpawner.remove = True

# Local only: any username, no password (replaced by GitLab later)
c.JupyterHub.authenticator_class = "dummy"
c.Authenticator.allow_all = True
