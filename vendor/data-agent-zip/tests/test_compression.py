import zipfile

import numpy as np
import pandas as pd

from data_agent_zip.connector import ZipConnector


def test_all_entries_are_deflated(tmp_path):
    """Every file the connector writes must be compressed (SER-6482)."""
    path = tmp_path / "extract.zip"
    conn = ZipConnector(zipfile_path=str(path))
    conn.connect()

    df = pd.DataFrame(
        np.random.randint(0, 10**4, size=(10**4, 4)),
        columns=list("ABCD"),
        index=pd.date_range("2026-01-01", freq="1min", periods=10**4),
    )
    df.index.name = "timestamp"
    conn.write_group_values_period("grp.csv", df)
    conn.write_tag_attributes({"grp.csv::A": {"Name": "A", "EngUnits": "degF"}})
    conn.disconnect()

    with zipfile.ZipFile(path) as zf:
        infos = zf.infolist()
        assert infos
        for info in infos:
            assert info.compress_type == zipfile.ZIP_DEFLATED, info.filename
        data = [i for i in infos if i.filename.startswith("data/")]
        assert data and all(i.compress_size < i.file_size / 2 for i in data)

    # Round trip: data reads back unchanged from the compressed archive
    conn = ZipConnector(zipfile_path=str(path))
    conn.connect()
    df1 = conn.read_group_values_period("grp.csv")
    conn.disconnect()
    pd.testing.assert_frame_equal(df1, df, check_freq=False, check_dtype=False)
