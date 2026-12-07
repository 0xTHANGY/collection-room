# Records photos

Put owner photos in `assets/records/src/` using each record's ID from
`data/records.csv`. Accepted extensions are JPG, JPEG, PNG and WebP.

- `records-001-cover.jpg` for the front sleeve
- `records-001-disc.jpg` for the optional disc photo
- `records-001-back.jpg` for the optional rear sleeve

Use one source file per ID and view. From the repository root, run
`python3 tools/records_import.py` with Pillow installed. The importer writes
`records-001-cover-400.webp` and `records-001-cover-800.webp` here, with the
same pattern for disc and back photos. Covers receive a centered square crop.
Disc and back photos keep their aspect ratio. All derivatives omit source
metadata. The source photos stay in place. Keep originals out of public
deployments.
