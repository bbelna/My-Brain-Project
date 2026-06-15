#!/usr/bin/env python3
"""Scan all DICOM series, classify sequences, flag diffusion data."""
import os, glob, sys
import pydicom
from collections import defaultdict

ROOT = "dicom"
rows = []
for d in sorted(os.listdir(ROOT)):
    sd = os.path.join(ROOT, d)
    if not os.path.isdir(sd):
        continue
    files = sorted(glob.glob(os.path.join(sd, "*")))
    if not files:
        continue
    n = len(files)
    # read first file fully, scan a few for diffusion bvals
    try:
        ds = pydicom.dcmread(files[0], stop_before_pixels=True, force=True)
    except Exception as e:
        rows.append((d, n, "UNREADABLE", str(e)[:40], "", "", "", ""))
        continue

    def g(tag, default=""):
        return str(getattr(ds, tag, default))

    modality = g("Modality")
    series_desc = g("SeriesDescription")
    protocol = g("ProtocolName")
    seq_name = g("SequenceName")
    scan_seq = g("ScanningSequence")
    seq_var = g("SequenceVariant")
    rows_px = g("Rows"); cols_px = g("Columns")
    tr = g("RepetitionTime"); te = g("EchoTime")
    thick = g("SliceThickness")
    px = getattr(ds, "PixelSpacing", "")
    manuf = g("Manufacturer")
    model = g("ManufacturerModelName")
    mag = g("MagneticFieldStrength")
    body = g("BodyPartExamined")
    study = g("StudyDescription")
    date = g("StudyDate")

    # diffusion detection: scan bvalues across files
    bvals = set()
    diff_tags = [
        (0x0018, 0x9087),  # DiffusionBValue (standard)
        (0x0019, 0x100c),  # GE bvalue
        (0x0043, 0x1039),  # GE bvalue array
        (0x2001, 0x1003),  # Philips
    ]
    sample = files[:: max(1, n // 20)] or files
    for f in sample:
        try:
            d2 = pydicom.dcmread(f, stop_before_pixels=True, force=True)
        except Exception:
            continue
        for grp, el in diff_tags:
            if (grp, el) in d2:
                try:
                    v = d2[(grp, el)].value
                    if isinstance(v, (list, tuple, bytes)):
                        for x in v:
                            try: bvals.add(int(float(x)))
                            except Exception: pass
                    else:
                        bvals.add(int(float(v)))
                except Exception:
                    pass
    is_diff = ("DIFFUSION" in scan_seq.upper()) or ("EP" in scan_seq.upper() and "diff" in (series_desc+protocol).lower()) or len([b for b in bvals if b and b > 0]) > 0 or "dti" in (series_desc+protocol).lower() or "dwi" in (series_desc+protocol).lower()

    label = series_desc or protocol or seq_name
    rows.append((d[:30]+"...", n, modality, label[:34], f"{rows_px}x{cols_px}",
                 f"TR{tr}/TE{te}", f"th{thick}", ("DWI bvals="+str(sorted(bvals)) if is_diff else "")))

print(f"{'series':33} {'#':>4} {'mod':4} {'description':34} {'matrix':10} {'TR/TE':16} {'thick':8} diffusion")
print("-"*150)
for r in rows:
    print(f"{r[0]:33} {r[1]:>4} {r[2]:4} {r[3]:34} {r[4]:10} {r[5]:16} {r[6]:8} {r[7]}")

# print study-level info once
print("\n=== Study info (from last readable series) ===")
for k in ["study","date","manuf","model","mag","body"]:
    pass
print(f"StudyDescription: {study}\nStudyDate: {date}\nScanner: {manuf} {model} {mag}T\nBodyPart: {body}")
