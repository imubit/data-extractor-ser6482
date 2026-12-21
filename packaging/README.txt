Imubit Data Extractor 0.4.6rc1 - TEST BUILD (SER-6482)
=======================================================

What changed
------------
Compared with 0.4.5, this build only changes how the output zip is written. Each
extraction zip is now compressed, so it should come out several times smaller (you
saw about 2 GB go down to 270 MB after re-zipping with 7-Zip). You should no longer
need to unzip and re-zip before importing to the platform.

The extracted data (CSV files and metadata) is exactly the same as before.

How to use
----------
Run data-extractor.exe the same way you run the current extractor. It needs the
same PI SDK / AF SDK setup as before.

Please check
------------
1. Run a small extraction (a few tags, a day or two) with this build.
2. Compare the zip size with what 0.4.5 produces for the same tags and dates.
3. Open the zip in File Explorer or 7-Zip and confirm the files are there.
4. Import it to the platform as usual and confirm it loads.
Report results on SER-6482.

Notes
-----
- This is a test build, not an official release. The .exe is NOT code-signed, so
  Windows SmartScreen may warn, and some sites' software policies may block
  unsigned programs. Don't try to get around a block; tell us on SER-6482.
- SHA256.txt has the checksum of data-extractor.exe.
- If anything looks wrong, go back to 0.4.5 from the Knowledge Base.
