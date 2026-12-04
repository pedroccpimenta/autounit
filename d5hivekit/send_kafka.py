# d5hivekit/send_kafka.py
import json

from . import state


def send_kafka(topic, msg, kafka_creds="PCP-kafka_mosure"):
    """Send one message to Kafka. Return (status_message, n_bytes, error)."""
    topic = topic.strip().replace(" ", "_")
    try:
        from confluent_kafka import Producer

        if state.enviro == "google colab":
            from google.colab import userdata
            kcreds = json.loads(userdata.get(f"{kafka_creds}.json"))
            pemloc = f"{kafka_creds}.pem"
            with open(pemloc, "w") as fh:
                fh.write(userdata.get(f"{kafka_creds}.pem"))
        else:
            folder = "/etc/secrets" if state.enviro == "render" else "./secrets"
            with open(f"{folder}/{kafka_creds}.json", "r") as fh:
                kcreds = json.load(fh)
            pemloc = f"{folder}/{kafka_creds}.pem"

        names = ["bootstrap.servers", "security.protocol", "sasl.mechanisms",
                 "sasl.username", "sasl.password"]
        conf = {n: kcreds[n] for n in names}
        conf["ssl.ca.location"] = pemloc

        payload = json.dumps(msg, default=str).encode("utf-8")

        p = Producer(conf)
        p.produce(topic, key="script", value=payload)

        if p.flush(30):
            error = "not sent within 30 s"
            return f"[d5hivekit.send_kafka()] 🚧 📜 {kafka_creds}/{topic}: {error}", 0, error

        return (f"[d5hivekit.send_kafka()] ✅ 📜 message handed to {kafka_creds}/{topic} ({len(payload)} bytes)",
                len(payload), None)

    except Exception as err:
        error = f"{type(err).__name__}: {err}"
        return f"[d5hivekit.send_kafka()] 🚧 📜 Error in {kafka_creds}/{topic}: {error}", 0, error