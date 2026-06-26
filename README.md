# MIUI LSA/LSAV Converter

A small Python tool to convert encrypted Xiaomi MIUI Gallery **Secret Album** files
(`.lsa` photos and `.lsav` videos) back to their original formats (JPEG, PNG, GIF, MP4, MKV, WEBP).

When you hide media in the MIUI Gallery vault, files are stored encrypted with the
`.lsa` / `.lsav` extension. They use **AES-128 in CTR mode** with a fixed key and IV
embedded in the Gallery app, so the same parameters work across all Xiaomi devices.

- `.lsa` (photos): the **entire** file is encrypted.
- `.lsav` (videos): only the **first 1024 bytes** (container header) are encrypted; the rest is plaintext.

The original file type is detected from magic-byte signatures after decryption and the
correct extension is applied automatically.

## Requirements

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Convert every .lsa / .lsav in a folder (output written to the same folder)
python lsa_converter.py /path/to/folder

# Convert a single file
python lsa_converter.py /path/to/file.lsa

# Write the results to a separate output folder
python lsa_converter.py /path/to/folder --output /path/to/out
```

## Disclaimer

This tool only works on files **you own** and can already access on your own device.
It does not break any account protection or bypass authentication — it simply reverses
the local at-rest encoding used by the MIUI Gallery. Use it to recover your own media,
for example after a factory reset or when migrating away from a Xiaomi phone.

## License

MIT — see [LICENSE](LICENSE).
