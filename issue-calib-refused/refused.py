"""What psana2 does when the calibration service refuses ONE request.
usage: python refused.py good|list|data [folder with calib modules of another version]
The refusal (HTTP 500) is made up inside this process; the service itself refuses nothing. Public run, S3DF."""
import sys, os, importlib, requests, numpy as np
import psana.pscalib.calib.MDBWebUtils as wu
mode, exp, run, name = sys.argv[1], "mfx100848724", 51, "epix100_0"
if len(sys.argv) > 2:                                   # try the modules of another version, e.g. today's master
    for n in ("CalibConstants", "MDBUtils", "MDBWebUtils"):
        m = importlib.import_module("psana.pscalib.calib." + n)
        exec(compile(open(f"{sys.argv[2]}/{n}.py").read(), n + ".py", "exec"), m.__dict__)
real, refused, ped = wu.get, [], [None]
def get(url, *a, **k):
    if mode == "list" and f"/cdb_{exp}/epix100" in url and "gridfs" not in url or mode == "data" and ped[0] and ped[0] in url:
        refused.append(url); r = requests.models.Response(); r.status_code = 500; r.reason = "made up"; return r
    return real(url, *a, **k)
if mode == "data":                                      # learn which file holds this run's pedestals
    gd = wu.get_data_for_doc
    def look(db, doc, **k):
        if doc.get("ctype") == "pedestals": ped[0] = str(doc["id_data"])
        return gd(db, doc, **k)
    wu.get_data_for_doc = look
wu.get = get
from psana import DataSource
r = next(DataSource(exp=exp, run=run, dir="/sdf/data/lcls/ds/prj/public01/xtc", detectors=[name]).runs())
det = r.Detector(name); p = det.raw._calibconst.get("pedestals")
for evt in r.events():
    raw, cal = det.raw.raw(evt), det.raw.calib(evt)
    if raw is not None: break
own = p is not None and p[1]["experiment"] == exp
print(f"requests refused     : {len(refused)}")
print(f"pedestals taken from : {'this experiment, run %s' % p[1]['run'] if own else 'ANOTHER experiment'}, data {'loaded' if p[0] is not None else 'MISSING (None)'}")
print(f"median of raw / calib: {np.median(raw):.1f} / {'None' if cal is None else '%.1f' % np.median(cal)}")
