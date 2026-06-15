#!/usr/bin/env python
"""Walk the dicom/ tree, read one representative file per series, classify sequences."""
import os, sys, glob, json
import pydicom
from pydicom.tag import Tag

DICOM_ROOT = sys.argv[1] if len(sys.argv) > 1 else "dicom"

def g(ds, name, default=""):
    return getattr(ds, name, default)

def find_bval(ds):
    """Try several known diffusion b-value tags (vendor-specific)."""
    cands = [
        Tag(0x0018, 0x9087),  # standard DiffusionBValue
        Tag(0x0019, 0x100C),  # GE
        Tag(0x0043, 0x1039),  # GE alt (first element)
        Tag(0x0018, 0x0024),  # sequence name sometimes encodes
    ]
    vals = []
    for t in [Tag(0x0018,0x9087), Tag(0x0019,0x100C), Tag(0x0043,0x1039)]:
        if t in ds:
            try:
                v = ds[t].value
                if isinstance(v, (list, tuple)):
                    v = v[0]
                vals.append(("%04x,%04x" % (t.group, t.element), str(v)))
            except Exception:
                pass
    return vals

series = {}
for sd in sorted(os.listdir(DICOM_ROOT)):
    sdir = os.path.join(DICOM_ROOT, sd)
    if not os.path.isdir(sdir):
        continue
    files = [f for f in glob.glob(os.path.join(sdir, "*")) if os.path.isfile(f)]
    if not files:
        continue
    # read representative file
    ds = None
    for f in files[:3]:
        try:
            ds = pydicom.dcmread(f, stop_before_pixels=True, force=True)
            break
        except Exception as e:
            continue
    if ds is None:
        series[sd] = {"error": "unreadable", "nfiles": len(files)}
        continue
    info = {
        "nfiles": len(files),
        "Modality": str(g(ds, "Modality")),
        "SeriesNumber": str(g(ds, "SeriesNumber")),
        "SeriesDescription": str(g(ds, "SeriesDescription")),
        "ProtocolName": str(g(ds, "ProtocolName")),
        "SequenceName": str(g(ds, "SequenceName")),
        "ScanningSequence": str(g(ds, "ScanningSequence")),
        "SequenceVariant": str(g(ds, "SequenceVariant")),
        "ImageType": str(g(ds, "ImageType")),
        "MRAcquisitionType": str(g(ds, "MRAcquisitionType")),
        "SliceThickness": str(g(ds, "SliceThickness")),
        "PixelSpacing": str(g(ds, "PixelSpacing")),
        "Rows": str(g(ds, "Rows")),
        "Columns": str(g(ds, "Columns")),
        "TR": str(g(ds, "RepetitionTime")),
        "TE": str(g(ds, "EchoTime")),
        "FlipAngle": str(g(ds, "FlipAngle")),
        "Manufacturer": str(g(ds, "Manufacturer")),
        "ModelName": str(g(ds, "ManufacturerModelName")),
        "BodyPart": str(g(ds, "BodyPartExamined")),
        "PatientID": str(g(ds, "PatientID")),
        "StudyDate": str(g(ds, "StudyDate")),
        "StudyDescription": str(g(ds, "StudyDescription")),
        "MagneticFieldStrength": str(g(ds, "MagneticFieldStrength")),
        "bval_tags": find_bval(ds),
    }
    series[sd] = info

# print summary table
print(json.dumps(series, indent=2))
print("\n\n===== SUMMARY =====")
for uid, info in series.items():
    if "error" in info:
        print(f"{uid[:40]:42s} ERROR {info}")
        continue
    diff = " *DWI?*" if info["bval_tags"] else ""
    print(f"#{info['SeriesNumber']:>4s} n={info['nfiles']:>4d}  {info['Modality']:>3s}  "
          f"{info['SeriesDescription'][:38]:40s} | {info['Rows']}x{info['Columns']} "
          f"thk={info['SliceThickness']} {info['MRAcquisitionType']}{diff}")
