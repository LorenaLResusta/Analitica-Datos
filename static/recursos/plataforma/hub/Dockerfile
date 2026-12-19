FROM jupyterhub/jupyterhub:5
RUN pip install --no-cache-dir dockerspawner jupyterhub-nativeauthenticator jupyterhub-idle-culler
COPY jupyterhub_config.py /srv/jupyterhub/jupyterhub_config.py
