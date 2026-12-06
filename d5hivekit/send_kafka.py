# d5hivekit/send_kafka.py
import json

from .get_secret import get_secret


def send_kafka(topic, msg, kafka_creds, kafka_cert=None):
    """Send one message to Kafka. Return (status_message, n_bytes, error)."""
    tag = "[d5hivekit.send_kafka()]"
    topic = topic.strip().replace(" ", "_")

    try:
        from confluent_kafka import Producer

        conf, error = get_secret(kafka_creds)
        if "manifesto" in conf.keys():
	        conf.pop("manifesto", None)       # a note for humans, not a Kafka setting


        if error:
            raise RuntimeError(error)

        if kafka_cert:
            conf.pop("ssl.ca.location", None)       # drop any old path from the JSON
            conf["ssl.ca.pem"], error = get_secret(kafka_cert)
            if error:
                raise RuntimeError(error)

        payload = json.dumps(msg, default=str).encode("utf-8")
        p = Producer(conf)
        p.produce(topic, key="script", value=payload)

        if p.flush(30):
            raise TimeoutError("not sent within 30 s")

        return (f"{tag} ✅ 📜 message handed to {kafka_creds}/{topic} ({len(payload)} bytes)",
                len(payload), None)

    except Exception as err:
        error = f"{type(err).__name__}: {err}"
        return f"{tag} 🚧 📜 Error in {kafka_creds}/{topic}: {error}", 0, error