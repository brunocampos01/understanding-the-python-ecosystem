# Jupyter Server configuration (read by Notebook 7+ and JupyterLab).
# The Dockerfile copies this file to /root/.jupyter/jupyter_server_config.py

# Listen on every network interface, so the server is reachable from
# outside the container
c.ServerApp.ip = '0.0.0.0'

# The port the notebook server will listen on
c.ServerApp.port = 8888

# Whether to open in a browser after starting
c.ServerApp.open_browser = False

# Do not let users set a password from the login page
c.ServerApp.allow_password_change = False

# Delete files for real: a container usually has no trash folder
# https://github.com/jupyter/notebook/issues/3130
c.FileContentsManager.delete_to_trash = False
