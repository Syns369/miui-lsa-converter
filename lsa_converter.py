"""
Convertisseur de fichiers MIUI .lsa / .lsav vers leur format original (JPEG, PNG, MP4, etc.)
Usage:
    python lsa_converter.py <fichier_ou_dossier> [--output <dossier_sortie>]
"""

import sys
import argparse
from pathlib import Path
from Crypto.Cipher import AES

# Clé AES-128 : premiers 16 bytes du certificat de l'APK MIUI Gallery
KEY = bytes.fromhex("3082046c30820354a003020102020900")

# IV fixe hardcodé dans l'app
IV = (22696201676385068962342234041843478898).to_bytes(16, "big")

# Signatures magic bytes -> extension
MAGIC_SIGNATURES = [
    (b"\xff\xd8\xff", "jpg"),
    (b"\x89PNG\r\n\x1a\n", "png"),
    (b"GIF87a", "gif"),
    (b"GIF89a", "gif"),
    (b"\x00\x00\x00\x18ftyp", "mp4"),
    (b"\x00\x00\x00\x1cftyp", "mp4"),
    (b"\x00\x00\x00 ftyp", "mp4"),
    (b"\x1aE\xdf\xa3", "mkv"),
    (b"RIFF", "webp"),  # RIFF....WEBP
    (b"\x00\x00\x00\x0cftyp", "mp4"),
]


def detect_extension(data: bytes) -> str:
    for magic, ext in MAGIC_SIGNATURES:
        if data[: len(magic)] == magic:
            if ext == "webp" and data[8:12] == b"WEBP":
                return "webp"
            elif ext == "webp":
                return "avi"
            return ext
    return "bin"


def new_cipher():
    return AES.new(KEY, AES.MODE_CTR, nonce=b"", initial_value=IV)


def decrypt_lsa(data: bytes) -> bytes:
    """Fichier photo : entièrement chiffré."""
    return new_cipher().decrypt(data)


def decrypt_lsav(data: bytes) -> bytes:
    """Fichier vidéo : seulement les 1024 premiers bytes sont chiffrés."""
    header_size = min(1024, len(data))
    decrypted_header = new_cipher().decrypt(data[:header_size])
    return decrypted_header + data[header_size:]


def convert_file(src: Path, output_dir: Path) -> Path | None:
    suffix = src.suffix.lower()
    if suffix not in (".lsa", ".lsav"):
        return None

    data = src.read_bytes()

    if suffix == ".lsa":
        decrypted = decrypt_lsa(data)
    else:
        decrypted = decrypt_lsav(data)

    ext = detect_extension(decrypted)
    # Nom de sortie = partie avant le hash (ex: IMG20220428184831)
    stem = src.stem.split(".")[0]
    out_path = output_dir / f"{stem}.{ext}"

    # Evite d'ecraser si doublon
    counter = 1
    while out_path.exists():
        out_path = output_dir / f"{stem}_{counter}.{ext}"
        counter += 1

    out_path.write_bytes(decrypted)
    return out_path


def main():
    parser = argparse.ArgumentParser(description="Convertit des fichiers MIUI .lsa/.lsav")
    parser.add_argument("source", help="Fichier .lsa/.lsav ou dossier contenant ces fichiers")
    parser.add_argument("--output", "-o", help="Dossier de sortie (défaut: sous-dossier 'converted')")
    args = parser.parse_args()

    source = Path(args.source)

    if source.is_file():
        files = [source]
        default_output = source.parent
    elif source.is_dir():
        files = list(source.glob("*.lsa")) + list(source.glob("*.lsav"))
        default_output = source
    else:
        print(f"Erreur : '{source}' n'existe pas.")
        sys.exit(1)

    output_dir = Path(args.output) if args.output else default_output
    output_dir.mkdir(parents=True, exist_ok=True)

    if not files:
        print("Aucun fichier .lsa ou .lsav trouve.")
        sys.exit(0)

    print(f"Conversion de {len(files)} fichier(s) -> {output_dir}\n")

    ok, errors = 0, 0
    for f in sorted(files):
        try:
            out = convert_file(f, output_dir)
            if out:
                print(f"  OK  {f.name}  ->  {out.name}")
                ok += 1
        except Exception as e:
            print(f"  ERR {f.name}  ->  {e}")
            errors += 1

    print(f"\nTermine : {ok} converti(s), {errors} erreur(s).")
    print(f"Fichiers sauvegardes dans : {output_dir.resolve()}")


if __name__ == "__main__":
    main()
