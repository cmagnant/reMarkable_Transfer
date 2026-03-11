#!/usr/bin/env python3
"""
Upload PDF books from a local folder to a reMarkable tablet via SCP/SSH.
Creates the required .metadata and .content JSON so the tablet recognizes each book.
Successful uploads are moved to a MOVED subfolder.
"""

import json
import sys
import time
import uuid
from pathlib import Path

# --- Configuration (loaded from config.json) ---
CONFIG_PATH = Path(__file__).resolve().parent / "config.json"


def load_config() -> dict:
    """Load config from config.json in the script directory."""
    if not CONFIG_PATH.is_file():
        print(f"Config file not found: {CONFIG_PATH}", file=sys.stderr)
        sys.exit(1)
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return json.load(f)


def get_pdf_page_count(pdf_path: Path) -> int:
    """Get number of pages in PDF. Returns 1 if pypdf not available."""
    try:
        from pypdf import PdfReader
        reader = PdfReader(str(pdf_path))
        return len(reader.pages)
    except Exception:
        return 1


def make_metadata(visible_name: str) -> dict:
    """Build .metadata JSON for xochitl."""
    return {
        "deleted": False,
        "lastModified": str(int(time.time() * 1000)),
        "metadatamodified": False,
        "modified": False,
        "parent": "",
        "pinned": False,
        "synced": False,
        "type": "DocumentType",
        "version": 1,
        "visibleName": visible_name,
    }


def make_content(page_count: int) -> dict:
    """Build .content JSON for xochitl (PDF)."""
    return {
        "extraMetadata": {},
        "fileType": "pdf",
        "fontName": "",
        "lastOpenedPage": 0,
        "lineHeight": -1,
        "margins": "100",
        "pageCount": page_count,
        "textScale": 1,
        "transform": {
            "m11": 1, "m12": 0, "m13": 0,
            "m21": 0, "m22": 0, "m23": 0,
            "m31": 0, "m32": 0, "m33": 1,
        },
    }


def upload_book(
    sftp, books_dir: Path, moved_dir: Path, pdf_path: Path, xochitl_dir: str
) -> bool:
    """Upload one PDF to the tablet and move it to MOVED on success. Uses existing SFTP connection."""
    from io import BytesIO

    visible_name = pdf_path.stem  # filename without .pdf
    doc_uuid = str(uuid.uuid4())
    page_count = get_pdf_page_count(pdf_path)

    metadata = make_metadata(visible_name)
    content = make_content(page_count)

    try:
        # Upload PDF
        remote_pdf = xochitl_dir + doc_uuid + ".pdf"
        sftp.put(str(pdf_path), remote_pdf)

        # Upload .metadata
        remote_meta = xochitl_dir + doc_uuid + ".metadata"
        meta_bytes = json.dumps(metadata, indent=4).encode("utf-8")
        sftp.putfo(BytesIO(meta_bytes), remote_meta)

        # Upload .content
        remote_content = xochitl_dir + doc_uuid + ".content"
        content_bytes = json.dumps(content, indent=4).encode("utf-8")
        sftp.putfo(BytesIO(content_bytes), remote_content)
    except Exception as e:
        print(f"  Upload failed: {e}", file=sys.stderr)
        return False

    # Move local file to MOVED
    dest = moved_dir / pdf_path.name
    try:
        pdf_path.rename(dest)
    except Exception as e:
        print(f"  Upload OK but move to MOVED failed: {e}", file=sys.stderr)

    return True


def main() -> None:
    config = load_config()
    books_dir = Path(config["BOOKS_FOLDER"])
    moved_dir = books_dir / "MOVED"
    xochitl_dir = config["XOCHITL_DIR"]
    restart_xochitl = config.get("RESTART_XOCHITL_AFTER_UPLOAD", True)

    if not books_dir.is_dir():
        print(f"Books folder not found: {books_dir}", file=sys.stderr)
        sys.exit(1)

    moved_dir.mkdir(exist_ok=True)

    pdfs = [f for f in books_dir.iterdir() if f.is_file() and f.suffix.lower() == ".pdf"]
    if not pdfs:
        print("No PDF files found in", books_dir)
        return

    try:
        import paramiko
    except ImportError:
        print("Install paramiko: pip install paramiko", file=sys.stderr)
        sys.exit(1)

    tablet_ip = config["TABLET_IP"]
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(
            tablet_ip,
            username=config["TABLET_USER"],
            password=config["TABLET_PASSWORD"],
            timeout=15,
            allow_agent=False,
            look_for_keys=False,
        )
    except Exception as e:
        print(f"Cannot connect to tablet at {tablet_ip}: {e}", file=sys.stderr)
        sys.exit(1)

    sftp = client.open_sftp()
    ok = 0
    try:
        for pdf_path in pdfs:
            print(f"Uploading: {pdf_path.name} ...")
            if upload_book(sftp, books_dir, moved_dir, pdf_path, xochitl_dir):
                ok += 1
                print(f"  -> OK (moved to MOVED/)")
            else:
                print(f"  -> FAILED")

        if restart_xochitl and ok > 0:
            print("Restarting xochitl on tablet so new books appear...")
            stdin, stdout, stderr = client.exec_command("systemctl restart xochitl")
            stdout.channel.recv_exit_status()
    finally:
        sftp.close()
        client.close()

    print(f"\nDone: {ok}/{len(pdfs)} books uploaded and moved to MOVED.")


if __name__ == "__main__":
    main()
