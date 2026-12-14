"""Plotly figure helpers for the DoseBlind AI app (all axes in mm, dose in % of D_ref,max)."""
from __future__ import annotations

import numpy as np
import plotly.graph_objects as go

NAVY = "#0B1426"
PANEL = "#111D33"
CYAN = "#22D3EE"
TEAL = "#14B8A6"
RED = "#EF4444"
ORANGE = "#F59E0B"
TEXT = "#E2E8F0"
MUTED = "#94A3B8"

DOSE_CS = [[0.0, "#0B1426"], [0.25, "#0E3A5A"], [0.5, "#0F7C8C"], [0.75, "#22D3EE"], [1.0, "#F0FDFF"]]
RISK_CS = [[0.0, "#0B1426"], [0.3, "#3B2A1A"], [0.6, "#B45309"], [0.85, "#F59E0B"], [1.0, "#EF4444"]]
DEV_CS = [[0.0, "#38BDF8"], [0.42, "#0E2A3F"], [0.5, "#0B1426"], [0.58, "#3B1A1A"], [1.0, "#EF4444"]]


def _layout(fig, title, height=470):
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=TEXT)),
        paper_bgcolor=PANEL, plot_bgcolor=NAVY, font=dict(color=TEXT, family="Inter, Segoe UI, sans-serif"),
        height=height, margin=dict(l=50, r=20, t=50, b=80),
        legend=dict(orientation="h", y=-0.28, bgcolor="rgba(0,0,0,0)"),
    )
    fig.update_xaxes(title="x (mm)", gridcolor="#1E2B45", zeroline=False, constrain="domain")
    fig.update_yaxes(title="y (mm)", gridcolor="#1E2B45", zeroline=False, scaleanchor="x", scaleratio=1)
    return fig


def heat(Z, grid, title, cs=DOSE_CS, cbar="Dose (% of D_ref,max)", zmin=None, zmax=None, zmid=None, height=470):
    c = grid.coords
    hm = go.Heatmap(x=c, y=c, z=Z, colorscale=cs, zmin=zmin, zmax=zmax, zmid=zmid,
                    colorbar=dict(title=dict(text=cbar, side="right"), thickness=12),
                    hovertemplate="x=%{x:.0f} mm<br>y=%{y:.0f} mm<br>value=%{z:.2f}<extra></extra>")
    return _layout(go.Figure(hm), title, height)


def add_detectors(fig, m, tol, name="Initial array", color=CYAN, symbol="square", show_flags=True, size=7):
    v = m.valid
    fig.add_trace(go.Scatter(x=m.positions[v, 0], y=m.positions[v, 1], mode="markers", name=name,
                             marker=dict(symbol=symbol + "-open", size=size, color=color, line=dict(width=1.2)),
                             customdata=np.column_stack([m.expected[v], m.measured[v], m.residual[v]]),
                             hovertemplate="detector (%{x:.1f}, %{y:.1f}) mm<br>expected %{customdata[0]:.2f}%<br>"
                                           "measured %{customdata[1]:.2f}%<br>residual %{customdata[2]:+.2f}%<extra></extra>"))
    if show_flags:
        f = m.flags(tol)
        if f.any():
            fig.add_trace(go.Scatter(x=m.positions[f, 0], y=m.positions[f, 1], mode="markers",
                                     name=f"{name}: flagged |residual| >= {tol:g}%",
                                     marker=dict(symbol="x", size=size + 5, color=RED, line=dict(width=2))))
    return fig


def add_truth(fig, devs):
    for d in devs:
        r = 2 * d.sigma if d.kind == "gaussian" else d.length / 2
        col = RED if d.amplitude > 0 else "#38BDF8"
        fig.add_shape(type="circle", x0=d.x - r, x1=d.x + r, y0=d.y - r, y1=d.y + r,
                      line=dict(color=col, dash="dot", width=1.5))
    return fig


def residual_scatter(m, tol, title="Initial measurement: residual (measured - expected)"):
    v = m.valid
    fig = go.Figure(go.Scatter(
        x=m.positions[v, 0], y=m.positions[v, 1], mode="markers",
        marker=dict(size=11, symbol="square", color=m.residual[v], colorscale=DEV_CS, cmin=-2 * tol, cmax=2 * tol,
                    colorbar=dict(title=dict(text="Residual (% of D_ref,max)", side="right"), thickness=12),
                    line=dict(width=0.5, color="#334155")),
        hovertemplate="(%{x:.1f}, %{y:.1f}) mm<br>residual %{marker.color:+.2f}%<extra></extra>", name="detectors"))
    return _layout(fig, title)


def candidate_map(rec, title="Candidate translations: risk-weighted coverage score"):
    c, s = rec.candidates, rec.scores
    fig = go.Figure(go.Scatter(x=c[:, 0], y=c[:, 1], mode="markers",
                               marker=dict(size=14, symbol="square", color=s, colorscale=RISK_CS,
                                           colorbar=dict(title=dict(text="Score (a.u.)", side="right"), thickness=12)),
                               hovertemplate="shift (%{x:.0f}, %{y:.0f}) mm<br>score %{marker.color:.2f}<extra></extra>",
                               name="candidates"))
    if rec.shift is not None:
        fig.add_trace(go.Scatter(x=[rec.shift[0]], y=[rec.shift[1]], mode="markers", name="recommended",
                                 marker=dict(size=22, symbol="star", color=CYAN, line=dict(color="white", width=1))))
    fig = _layout(fig, title, 380)
    fig.update_xaxes(title="array shift Δx (mm)")
    fig.update_yaxes(title="array shift Δy (mm)")
    return fig


def bar_compare(names, vals, los, his, title, ytitle):
    cols = [CYAN if n.startswith("AI") else (MUTED if "Oracle" in n else TEAL) for n in names]
    fig = go.Figure(go.Bar(x=names, y=vals, marker_color=cols,
                           error_y=dict(type="data", symmetric=False, array=np.array(his) - np.array(vals),
                                        arrayminus=np.array(vals) - np.array(los), color=TEXT)))
    fig = _layout(fig, title, 420)
    fig.update_yaxes(title=ytitle, scaleanchor=None, rangemode="tozero")
    fig.update_xaxes(title="")
    return fig
