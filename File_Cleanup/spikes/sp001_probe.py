"""SP-001 throwaway probe: Ollama /v1 JSON Schema, vision input and VRAM use.

Run: uv run --with httpx --with pydantic --with pymupdf python spikes/sp001_probe.py
"""

import base64
import subprocess
import sys
import time
from typing import Literal

import httpx
import pymupdf
from pydantic import BaseModel, ConfigDict, Field, ValidationError

OLLAMA = "http://localhost:11434"
MODEL = "gemma4:12b"
RUNS = 3
VRAM_LIMIT_MIB = 16 * 1024
EXPECTED_FOLDER = "Documents/Receipts_Invoices"
FOLDERS = (
    "Documents/Finance_Taxes",
    EXPECTED_FOLDER,
    "Documents/Medical",
    "Documents/Legal_Contracts",
    "Documents/Manuals_Guides",
    "Media/Photos",
    "_Review",
)
# Deliberately never mentions JSON, so a valid reply shows the schema was enforced.
INSTRUCTION = "File this item into one of these folders: " + ", ".join(FOLDERS)
SNIPPET = "ACME HARDWARE  Receipt #4471  Hammer 12.99  Nails 4.50  TOTAL PAID 17.49"


class FileDecision(BaseModel):
    model_config = ConfigDict(extra="forbid")

    action: Literal["keep", "move", "quarantine"]
    target_folder: str
    confidence: float = Field(ge=0.0, le=1.0)
    reason: str = Field(min_length=1)


def receipt_png() -> bytes:
    page = pymupdf.open().new_page(width=300, height=200)
    page.insert_textbox(page.rect + (20, 20, -20, -20), SNIPPET.replace("  ", "\n"), fontsize=14)
    return page.get_pixmap(dpi=100).tobytes("png")


def ask(content: str | list) -> str:
    response = httpx.post(
        f"{OLLAMA}/v1/chat/completions",
        json={
            "model": MODEL,
            "messages": [{"role": "user", "content": content}],
            "temperature": 0,
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": "FileDecision", "schema": FileDecision.model_json_schema()},
            },
        },
        timeout=300,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


def probe(label: str, content: str | list) -> int:
    errors = 0
    for run in range(1, RUNS + 1):
        started = time.perf_counter()
        reply = ask(content)
        seconds = time.perf_counter() - started
        try:
            decision = FileDecision.model_validate_json(reply)
        except ValidationError as error:
            errors += 1
            print(f"{label} run {run}: SCHEMA ERROR {error}\n{reply}")
            continue
        errors += decision.target_folder != EXPECTED_FOLDER
        print(f"{label} run {run}: {seconds:.1f}s {decision.model_dump_json()}")
    return errors


def main() -> int:
    show = httpx.post(f"{OLLAMA}/api/show", json={"model": MODEL}, timeout=30).json()
    print("capabilities:", show["capabilities"])

    image_url = "data:image/png;base64," + base64.b64encode(receipt_png()).decode()
    errors = probe("text", f"{INSTRUCTION}\nFilename: scan_001.txt\nContent: {SNIPPET}")
    errors += probe(
        "image",
        [
            {"type": "text", "text": f"{INSTRUCTION}\nFilename: IMG_0001.png"},
            {"type": "image_url", "image_url": {"url": image_url}},
        ],
    )

    loaded = httpx.get(f"{OLLAMA}/api/ps", timeout=30).json()["models"]
    for model in loaded:
        print(
            f"loaded: {model['name']} size={model['size'] / 2**30:.1f}GiB "
            f"vram={model['size_vram'] / 2**30:.1f}GiB context={model.get('context_length')}"
        )
    used_mib = int(
        subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], text=True
        )
    )
    print(f"GPU memory used: {used_mib} MiB; errors: {errors}")
    return 0 if errors == 0 and used_mib < VRAM_LIMIT_MIB else 1


if __name__ == "__main__":
    sys.exit(main())
