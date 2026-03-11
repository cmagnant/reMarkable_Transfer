# reMarkable Book Uploader

Upload PDF books from your computer to a [reMarkable](https://remarkable.com/) tablet over SSH. The script copies each PDF into the tablet’s document store and creates the required metadata (`.metadata` and `.content` JSON) so the books show up in the device UI. Files that upload successfully are moved into a `MOVED` subfolder so you can track what’s already been synced.

## Requirements

- reMarkable tablet with SSH enabled
- Python 3.8+

## Enabling SSH on the reMarkable

This script needs SSH access to the tablet. **Follow the reMarkable’s official instructions** for turning on SSH:

- **USB:** On the tablet go to **Settings → Storage → USB web interface** and enable it when connected by cable (the tablet gets a fixed IP, often `10.11.99.1`).
- **Wi‑Fi (WLAN):** To use the script over Wi‑Fi instead of USB, use the reMarkable help/settings flow for **enabling SSH via WLAN** (e.g. **Settings → Help → General information → Copyrights and licenses** or the equivalent in your firmware). That flow explains how to turn on SSH over Wi‑Fi and may show the tablet’s IP.

Use the IP and password from the tablet’s instructions in `config.json` (`TABLET_IP` and `TABLET_PASSWORD`). Without SSH enabled (USB or WLAN), the script cannot connect.

## Setup

1. **Clone or download** this repo.

2. **Create a virtual environment** and install dependencies:
   ```bash
   python3 -m venv venv
   source venv/bin/activate   # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure the script** by editing `config.json` in the project root:

   | Key | Description |
   |-----|-------------|
   | `TABLET_IP` | Tablet IP (e.g. `10.11.99.1` for USB, or your Wi‑Fi IP) |
   | `TABLET_PASSWORD` | SSH password for the tablet |
   | `TABLET_USER` | SSH user (usually `root`) |
   | `BOOKS_FOLDER` | Full path to the folder containing your PDFs |
   | `XOCHITL_DIR` | Path to the document store on the tablet (default is fine) |
   | `RESTART_XOCHITL_AFTER_UPLOAD` | `true` to restart the UI after uploads so new books appear immediately |

   Set `TABLET_IP`, `TABLET_PASSWORD`, and `BOOKS_FOLDER` to match your setup. Leave `TABLET_USER` and `XOCHITL_DIR` as-is unless you know you need to change them.

## Usage

With the tablet connected (USB or on the same network) and config set:

```bash
python upload_books_to_remarkable.py
```

The script uploads every PDF in `BOOKS_FOLDER`, then moves each successfully uploaded file into `BOOKS_FOLDER/MOVED/`.
