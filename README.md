# reMarkable Book Uploader

Upload PDF books from your computer to a [reMarkable](https://remarkable.com/) tablet over SSH. The script copies each PDF into the tablet’s document store and creates the required metadata (`.metadata` and `.content` JSON) so the books show up in the device UI. Files that upload successfully are moved into a `MOVED` subfolder so you can track what’s already been synced.

## Requirements

- reMarkable tablet with SSH enabled (e.g. **Settings → Storage → USB web interface** when connected by USB)
- Python 3.8+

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
