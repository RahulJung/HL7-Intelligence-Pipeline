import hashlib
import os


def hash_patient_id(patient_id: str) -> str:
    salt = os.getenv("PATIENT_HASH_SALT", "synthetic-demo-salt")
    return hashlib.sha256(f"{salt}:{patient_id}".encode("utf-8")).hexdigest()
