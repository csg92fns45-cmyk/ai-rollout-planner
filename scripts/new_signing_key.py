#!/usr/bin/env python3
"""Alex only: make the public-key signing key for audit logs, on YOUR OWN computer.

Usage: python3 scripts/new_signing_key.py [--write-public]
       python3 scripts/new_signing_key.py --show-public [--write-public]
With no mode it makes a new Ed25519 key pair and prints the private key ONCE (base64 of its 32-byte seed).
Store it as AIRP_SIGNING_KEY in your environment settings. It is never written to disk, so if you lose it,
make a new one. It also prints the public key entry for keys/audit-public-keys.json.
  --show-public   print the public key entry for the AIRP_SIGNING_KEY already in your environment; the
                  private key is not printed
  --write-public  also append that entry to keys/audit-public-keys.json (then commit the file)
DO NOT run this in a shared or cloud workspace: anyone who can read its output or your history could copy
the private key and sign logs as you. Clear your terminal (and its scrollback) once you have stored the key.
The key_id is the full 64-character SHA-256 of the public key. Logs signed the old way (AIRP_AUDIT_KEY) keep working and are never re-signed.
"""

import base64
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "mcp_server"))
import audit  # noqa: E402
from cryptography.hazmat.primitives import serialization  # noqa: E402
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey  # noqa: E402

WARNING = ("WARNING: run this only on your own computer, never in a shared or cloud workspace. "
           "The private key is shown once and is not saved anywhere.")


def public_entry(private: Ed25519PrivateKey) -> dict:
    """The keys/audit-public-keys.json entry for a private key."""
    public = private.public_key()
    raw = public.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return {"key_id": audit.key_id_of(public), "alg": audit.ED25519,
            "public_key_b64": base64.b64encode(raw).decode("ascii"), "added": date.today().isoformat()}


def append_public(entry: dict) -> Path:
    """Add the entry to the committed list of public keys (refusing a key that is already listed)."""
    path = Path(audit.PUBLIC_KEYS_FILE)
    keys = audit.load_public_keys(path)
    if any(k.get("key_id") == entry["key_id"] for k in keys):
        raise ValueError(f"key {entry['key_id']} is already in {path.name}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps([*keys, entry], indent=2) + "\n", encoding="utf-8")
    return path


def main(argv: list[str]) -> int:
    args = argv[1:]
    if set(args) - {"--write-public", "--show-public"} or len(set(args)) != len(args):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    print(WARNING, file=sys.stderr)
    try:
        if "--show-public" in args:
            private = audit.signing_key()
            if private is None:
                print("AIRP_SIGNING_KEY is not set in this environment.", file=sys.stderr)
                return 1
            entry = public_entry(private)
        else:
            private = Ed25519PrivateKey.generate()
            entry = public_entry(private)
            seed = private.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw,
                                         serialization.NoEncryption())
            print("Your private key (shown once, store it as AIRP_SIGNING_KEY in your environment settings;\n"
                  "never commit it or give it to an agent; clear this terminal afterwards):\n")
            print(base64.b64encode(seed).decode("ascii"))
            print()
        print("Public key entry for keys/audit-public-keys.json:")
        print(json.dumps(entry, indent=2))
        if "--write-public" in args:
            print(f"\nAdded to {append_public(entry)}. Commit that file.")
    except (RuntimeError, ValueError, OSError) as exc:
        print(f"Could not finish: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
