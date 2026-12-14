"""Export of a simulated QA session (pure function, testable without Streamlit)."""
from __future__ import annotations

import io
import json
import zipfile
from dataclasses import asdict

import numpy as np
import pandas as pd


def export_zip(scn, m0=None, m1=None, rec=None, compare: pd.DataFrame | None = None, disclaimer: str = "") -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        meta = {"config": asdict(scn.plan.config), "disclaimer": disclaimer,
                "units": {"coordinates": "mm", "dose": "% of reference maximum (D_ref,max)"}}
        if rec is not None:
            meta["recommendation"] = {"shift_mm": rec.shift, "status": rec.status, "message": rec.message}
        z.writestr("scenario.json", json.dumps(meta, indent=2, default=float))
        for name, m in [("initial", m0), ("supplementary", m1)]:
            if m is not None:
                df = pd.DataFrame({"x_mm": m.positions[:, 0], "y_mm": m.positions[:, 1], "expected_pct": m.expected,
                                   "measured_pct": m.measured, "residual_pct": m.residual, "valid": m.valid})
                z.writestr(f"{name}_measurement.csv", df.to_csv(index=False))
        if compare is not None:
            z.writestr("comparison_retrospective.csv", compare.to_csv(index=False))
        s = io.StringIO()
        np.savetxt(s, scn.plan.reference, fmt="%.3f", delimiter=",")
        z.writestr("reference_dose_pct.csv", s.getvalue())
    return buf.getvalue()
