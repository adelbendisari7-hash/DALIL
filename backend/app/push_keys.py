"""Crée une paire de clés VAPID pour les notifications (Web Push) et l'affiche, à copier dans l'environnement :

    python -m app.push_keys

DALIL_PUSH_VAPID_PUBLIC_KEY (donnée aux navigateurs) et DALIL_PUSH_VAPID_PRIVATE_KEY (secrète : jamais dans git,
dans les secrets de l'hébergeur). Changer de clés désabonne tous les téléphones : ne le faire qu'une fois.
"""
import base64

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec


def _b64(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def generate() -> tuple[str, str]:
    key = ec.generate_private_key(ec.SECP256R1())
    private = key.private_bytes(serialization.Encoding.DER, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    public = key.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
    return _b64(public), _b64(private)


if __name__ == "__main__":
    pub, priv = generate()
    print(f"DALIL_PUSH_PROVIDER=webpush\nDALIL_PUSH_VAPID_PUBLIC_KEY={pub}\nDALIL_PUSH_VAPID_PRIVATE_KEY={priv}")
    print("DALIL_PUSH_SUBJECT=mailto:<adresse de contact de l'équipe>")
