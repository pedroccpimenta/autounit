# d5hivekit/get_enviro.py

import datetime
import os
import socket
import sys
from urllib.parse import quote, unquote

from . import state

HUBS = {
    "eosc eu node": "https://eu-2.notebooks.open-science-cloud.ec.europa.eu",
    "copernicus dataspace": "https://jupyterhub.dataspace.copernicus.eu",
}




def get_enviro(verbose=False):
    """Return a dict describing where the d5-bee is flying."""
    caller = sys._getframe(1).f_globals     # the script or notebook calling this
    env = os.environ
    img = env.get("JUPYTER_IMAGE") or env.get("JUPYTER_IMAGE_SPEC", "")
    home = os.path.expanduser("~")

    # 1. environment
    if "google.colab" in sys.modules:
        enviro = "google colab"
    elif "RENDER" in env:
        enviro = "render"
    elif "KAGGLE_KERNEL_RUN_TYPE" in env:
        enviro = "kaggle"
    elif "DEEPNOTE_PROJECT_ID" in env:
        enviro = "deepnote"
    elif "cloudferro" in img:
        enviro = "copernicus dataspace"
    elif "eginotebooks" in img:
        enviro = "eosc eu node"
    else:
        enviro = env.get("CONDA_DEFAULT_ENV", "unknown")

    # 2. working folder
    work_dir = {
        "google colab": "/content",
        "kaggle": "/kaggle/working",
        "deepnote": "/work",
        "eosc eu node": home,
        "copernicus dataspace": home,
    }.get(enviro, os.getcwd())

    # 3. file name and url
    file_name, url = "unknown", None
    try:
        if enviro == "google colab":
          import requests
          session = requests.get("http://172.28.0.12:9000/api/sessions",
                                  timeout=5).json()[0]
          file_name = unquote(session["name"])
          file_id = session["path"].split("fileId=")[-1]
          url = f"https://colab.research.google.com/drive/{unquote(file_id)}"
        elif enviro == "kaggle":
            file_name = "kaggle-notebook"  
            url = None
        elif enviro in HUBS:
            path = env["JPY_SESSION_NAME"]
            file_name = os.path.basename(path)
            rel = os.path.relpath(path, env["HOME"])
            url = f"{HUBS[enviro]}{env['JUPYTERHUB_SERVICE_PREFIX']}lab/tree/{quote(rel)}"
        elif "__file__" in caller:                  # .py script
            file_name = os.path.basename(caller["__file__"])
        elif "__vsc_ipynb_file__" in caller:        # notebook in VS Code
            file_name = os.path.basename(caller["__vsc_ipynb_file__"])
        else:                                       # local Jupyter
            import ipynbname
            file_name = ipynbname.path().name
    except Exception as e:
        print("could not get file name/url:", e)


    # 4. host name and public IP
    hostname = socket.gethostname()

    try:
        import requests
        response = requests.get("https://api.ipify.org", timeout=5)
        response.raise_for_status()
        ip = response.text.strip()
    except Exception:
        ip = "unknown"

    now = str(datetime.datetime.now())[0:19]
    today = now[:10]

    info = {
        "enviro": enviro,
        "work_dir": work_dir,
        "script_name": file_name,
        "url": url,
        "prefix": None if file_name == "unknown" else file_name[:3],
        "user": None if file_name == "unknown" else file_name[:3],
        "hostname": hostname,
        "ip": ip,
        "now":now,
        "today":today
    }


    if enviro=="google colab":
      from google.colab import userdata  


    if verbose:
        for key, value in info.items():
            print(f"{key}: {value}")



    vars(state).update(info)

    return info



import subprocess

CLOUD_NOTEBOOKS = {"google colab", "kaggle", "deepnote",
                   "copernicus dataspace", "eosc eu node"}

def install(enviro, *packages):
    """pip install the packages a bee needs, in cloud notebooks only."""
    if enviro in CLOUD_NOTEBOOKS and packages:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", *packages],
                       check=True)