# assemble_raw.py

[Overall structure](../README.md) · [Source file](../../simulated%20timing/python/assemble_raw.py)

Reassembles a saved raw-output ZIP from its parts and verifies the recorded hashes.

**Input:** A directory supplied with `--results`, containing `raw_archive_manifest.json` and its listed archive parts, commonly `raw_outputs.zip.partNNN`.

**Output:** The archive named in the manifest, commonly `raw_outputs.zip`. A temporary `.zip.tmp` file is used while joining parts; status is printed.

**Connections:** Supports saved-data extraction for pilots and archived studies. It does not execute scheduling policies or experiments.
