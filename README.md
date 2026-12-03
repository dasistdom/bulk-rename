# bulk-rename

Rename hundreds of files at once, safely. No dependencies, just Python 3.9+.

- **Preview first:** nothing is renamed until you add `--apply`
- Number files: `holiday_001.jpg`, `holiday_002.jpg`, …
- Add the file date: `2026-12-03_invoice.pdf`
- Replace text, make names lowercase, filter by file type
- Refuses to overwrite files or give two files the same name

## Usage

```bash
# Preview: number all photos
python bulk_rename.py ./photos --pattern "holiday_{n:03}{ext}"

# Replace spaces with underscores and make everything lowercase
python bulk_rename.py ./scans --replace " " "_" --lower --apply

# Put the modified date in front of every PDF
python bulk_rename.py ./invoices --pattern "{date}_{stem}{ext}" --only .pdf --apply
```

Pattern fields: `{n}` number, `{stem}` old name without extension, `{ext}` extension, `{date}` modified date (YYYY-MM-DD).

Example preview:

```
IMG_4821.JPG  ->  holiday_001.JPG
IMG_4822.JPG  ->  holiday_002.JPG

Preview only: 2 files. Add --apply to rename.
```

## Tests

```bash
pip install pytest
pytest
```

## Need something custom?

Sorting files into folders, renaming from an Excel list, or a full automation for your workflow? I build custom Python scripts:

- [Python automation for Excel, CSV and file tasks](https://www.fiverr.com/dominikschuller/automate-your-repetitive-tasks-with-a-custom-python-script)
- [Fix, debug or update your Python script](https://www.fiverr.com/dominikschuller/fix-debug-or-update-your-python-script)

## License

MIT
