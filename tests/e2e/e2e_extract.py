"""Run the extractor's own copy flow (fake historian -> zip) and report compression."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "shim"))
import datetime as dt, sys, zipfile
from data_agent.local_agent import LocalAgent

out = sys.argv[1]
with LocalAgent(enable_persistance=False) as agent:
    api = agent.api
    api.create_connection(conn_name="src", conn_type="fake", enabled=True, ignore_existing=True)
    def leaves(f=""):
        for k, v in api.list_tags(conn_name="src", filter=f).items():
            if v.get("HasChildren"):
                yield from leaves(k)
            else:
                yield k
    tags = list(leaves())[:6]
    dest = api.create_connection(conn_name="dest", conn_type="zip", enabled=True,
                                 ignore_existing=True, zipfile_path=out)
    api.copy_attributes(src_conn="src", tags=tags, dest_conn=dest["name"], dest_group="g")
    api.copy_period(src_conn="src", tags=tags, dest_conn=dest["name"], dest_group="g",
                    first_timestamp=dt.datetime(2026, 1, 1), last_timestamp=dt.datetime(2026, 1, 15),
                    time_frequency="1 min", on_conflict="ask")
    api.disable_connection("dest") if hasattr(api, "disable_connection") else None
    api.delete_connection("dest") if hasattr(api, "delete_connection") else None

with zipfile.ZipFile(out) as z:
    raw = sum(i.file_size for i in z.infolist()); comp = sum(i.compress_size for i in z.infolist())
    kinds = sorted({ {0: "Stored", 8: "Deflated"}[i.compress_type] for i in z.infolist()})
    print(f"tags={len(tags)} files={len(z.infolist())} method={kinds} raw={raw/1e6:.2f}MB zip={comp/1e6:.2f}MB", end=" ")
    ok = z.testzip() is None
    print("testzip=" + ("OK" if ok else "BAD"))
    assert ok, "archive failed integrity check"
    assert kinds == ["Deflated"], f"expected all entries deflated, got {kinds}"
    assert len(tags) > 0 and len(z.infolist()) > 1, "nothing was extracted"
