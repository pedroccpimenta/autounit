# d5hivekit/get_secret.py
import json
import os
import re
import textwrap

from . import state


def get_secret(file):
    """Return (creds, None) on success, or (None, error_message)."""
    if state.enviro is None:
        raise RuntimeError("call get_enviro() first")   # a bug in the bee: fail loudly

        print(" > enviro: ", enviro)
    try:
        if state.enviro == "google colab":
            from google.colab import userdata
            file = os.path.basename(file)
            text = userdata.get(file)
        elif state.enviro == "kaggle":
            from kaggle_secrets import UserSecretsClient
            file = os.path.basename(file)
            text = UserSecretsClient().get_secret(file)

            if file.endswith(".pem"):                 # Kaggle flattens line breaks
                body = re.sub(r"-----[A-Z ]+-----|\s", "", text)
                text = ("-----BEGIN CERTIFICATE-----\n"
                        + "\n".join(textwrap.wrap(body, 64))
                        + "\n-----END CERTIFICATE-----\n")

        else:
            if state.enviro == "render":
                path = os.path.join("/etc/secrets", os.path.basename(file))
                if os.path.exists(path):
                    file = path
            if not os.path.dirname(file):
                file = os.path.join("secrets", file)
            with open(file, "r", encoding="utf-8") as fh:
                text = fh.read()

        if not file.endswith(".json"):
            return text, None                 # .pem and other secrets: plain text

        return json.loads(text), None

    except json.JSONDecodeError as e:
        return None, f"invalid JSON in {file}, line {e.lineno}, column {e.colno}: {e.msg}"
    except Exception as e:
        return None, f"{file}: {type(e).__name__}: {e}"