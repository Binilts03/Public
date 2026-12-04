"""Reassemble the exact frozen Review-State release; refuse corrupt or incomplete input."""
from pathlib import Path
import hashlib
import zipfile
import io

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "innodata-review-state-release-with-evaluation-workflow.zip"
EXPECTED = "64f9ab7efca7cd80e1041d0175e76da46387aac3a9d4b54910f6c6c88fdf386e"
PARTS = 18

def main():
    blocks = []
    for index in range(PARTS):
        part = (ROOT / "parts" / f"part-{index:02d}.bin").read_bytes()
        size = 124912 if index == PARTS - 1 else 245760
        if len(part) != size:
            raise ValueError(f"Unexpected segment size: {index}")
        blocks.append(part)
    data = b"".join(blocks)
    if hashlib.sha256(data).hexdigest() != EXPECTED:
        raise ValueError("Archive SHA-256 mismatch")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if len(archive.namelist()) != 230 or archive.testzip() is not None:
            raise ValueError("Archive integrity check failed")
    with TARGET.open("xb") as output:
        output.write(data)
    print(f"Verified {len(data)} bytes: {TARGET}")

if __name__ == "__main__":
    main()
