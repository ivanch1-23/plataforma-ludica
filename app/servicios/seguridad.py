"""Utilidades criptográficas para hash y verificación de contraseñas."""

import hashlib
import hmac
import secrets

ALGORITMO = "pbkdf2_sha256"
ITERACIONES = 600_000
TAMANO_SAL_BYTES = 16


def generar_hash(contrasena: str) -> str:
    """Genera un hash PBKDF2-SHA256 con sal aleatoria de 16 bytes."""
    sal = secrets.token_bytes(TAMANO_SAL_BYTES)
    derivada = hashlib.pbkdf2_hmac(
        "sha256", contrasena.encode("utf-8"), sal, ITERACIONES
    )
    return f"{ALGORITMO}${ITERACIONES}${sal.hex()}${derivada.hex()}"


def verificar_contrasena(contrasena: str, hash_guardado: str) -> bool:
    """Verifica una contraseña contra su hash almacenado en tiempo constante."""
    partes = hash_guardado.split("$")
    if len(partes) != 4 or partes[0] != ALGORITMO:
        return False
    try:
        iteraciones = int(partes[1])
        sal = bytes.fromhex(partes[2])
        hash_esperado = bytes.fromhex(partes[3])
    except ValueError:
        return False

    derivada = hashlib.pbkdf2_hmac(
        "sha256", contrasena.encode("utf-8"), sal, iteraciones
    )
    return hmac.compare_digest(derivada, hash_esperado)
