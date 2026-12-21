"""Check that a PyInstaller-built data-extractor executable bundles the fixed zip connector.

Usage: python verify_bundle.py <path-to-exe>
Fails (non-zero exit) if data_agent_zip.connector is missing, if its metadata (needed for
the plugin entry point) is missing, or if the bundled connector does not use ZIP_DEFLATED.
"""
import sys
import types

from PyInstaller.archive.readers import CArchiveReader

exe = sys.argv[1]
carchive = CArchiveReader(exe)

pyz_name = next(n for n in carchive.toc if n.endswith(".pyz"))
pyz = carchive.open_embedded_archive(pyz_name)

module = "data_agent_zip.connector"
assert module in pyz.toc, f"{module} is not bundled in {exe}"

code = pyz.extract(module)


def all_names(co):
    names = set(co.co_names)
    for const in co.co_consts:
        if isinstance(const, types.CodeType):
            names |= all_names(const)
    return names


def writestr_has_compress_type(co):
    found = False
    for const in co.co_consts:
        if isinstance(const, types.CodeType):
            found |= writestr_has_compress_type(const)
        elif isinstance(const, tuple) and "compress_type" in const:
            found = True
    return found


names = all_names(code)
assert "ZIP_DEFLATED" in names, "bundled connector never references ZIP_DEFLATED"
assert writestr_has_compress_type(code), "bundled connector does not pass compress_type"

meta = [n for n in carchive.toc if "data_agent_zip" in n.lower() and "dist-info" in n.lower()]
assert meta, "data_agent_zip metadata missing: the 'zip' connector plugin would not load"

print(f"OK: {module} bundled with compress_type=ZIP_DEFLATED; metadata: {sorted(meta)[:3]}")
