"""
Subscriptions held by Brits — Plotly recreation (7 panels, age-group lines).
Layout: [ Film | gap | Music ] / [ Newspaper | gap | Magazine ] / … + full-width bottom.
"""

from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# --- Theme (Tableau B2VB–style dark dashboard) ---
BG_PAPER = "#111111"
BG_PLOT = "#1a1a1e"
GRID = "rgba(255, 255, 255, 0.07)"
TEXT = "#ffffff"
TEXT_MUTED = "#b4b4bd"
GRAY_LINE = "#4b5563"
ACCENT = "#A855F7"

# Readable UI font stack (Windows/macOS/Linux fallbacks)
FONT_UI = (
    "'Segoe UI Variable', 'Segoe UI', 'Inter', 'Helvetica Neue', "
    "Helvetica, Arial, sans-serif"
)

YEARS = list(range(2019, 2025))
AGE_GROUPS = ["18-24", "25-49", "50-64", "65+", "All Adults"]
DEFAULT_AGE_INDEX = 4

RNG = np.random.default_rng(77)
N_YEARS = len(YEARS)
T = np.linspace(0.0, 1.0, N_YEARS)

# Panel order matches subplot creation order (row-major, skipping empty middle column)
PANELS: list[tuple[int, int, str]] = [
    (1, 1, "FILM SUBSCRIPTION"),
    (1, 3, "MUSIC SUBSCRIPTION"),
    (2, 1, "NEWSPAPER SUBSCRIPTION"),
    (2, 3, "MAGAZINE SUBSCRIPTION"),
    (3, 1, "INFORMATION SUBSCRIPTION"),
    (3, 3, "OTHER SUBSCRIPTION"),
    (4, 1, "NO SUBSCRIPTION"),
]

N_PANELS = len(PANELS)
N_AGES = len(AGE_GROUPS)


def _annotation_to_dict(a) -> dict:
    if isinstance(a, dict):
        return dict(a)
    if hasattr(a, "to_plotly_json"):
        return a.to_plotly_json()
    return dict(a)


def _axis_xy(panel_index: int) -> tuple[str, str]:
    if panel_index == 0:
        return "x", "y"
    n = panel_index + 1
    return f"x{n}", f"y{n}"


def build_series() -> list[list[list[float]]]:
    """
    Synthetic data with reference-style “spaghetti”: year-to-year pivots, crossings,
    and uneven peaks/valleys (straight segments between years, no heavy smoothing).
    """
    # Rough vertical band per panel (mid %, half-width) — film-like lower % for p=0
    panel_mid = np.array([28.0, 34.0, 22.0, 18.0, 30.0, 20.0, 44.0], dtype=float)
    panel_hw = np.array([18.0, 22.0, 12.0, 11.0, 16.0, 11.0, 18.0], dtype=float)

    out: list[list[list[float]]] = []

    for p in range(N_PANELS):
        mid = float(panel_mid[p])
        hw = float(panel_hw[p])

        # Age cohort offsets — wide enough to interleave but not parallel railroad tracks
        age_shift = np.array([-1.0, -0.55, 0.05, 0.45, 0.85], dtype=float) * hw * 0.95
        age_shift += RNG.normal(0.0, hw * 0.08, size=N_AGES)

        panel_series: list[list[float]] = []

        for a in range(N_AGES):
            # Anchor first/last year loosely (Tableau-like) then let middle wander
            y0 = float(
                np.clip(
                    mid + age_shift[a] + RNG.normal(0, hw * 0.22),
                    2.0,
                    98.0,
                )
            )
            yN = float(
                np.clip(
                    mid
                    + age_shift[a] * float(RNG.uniform(-0.4, 1.1))
                    + RNG.normal(0, hw * 0.28)
                    + float(RNG.uniform(-hw * 0.35, hw * 0.45)),
                    2.0,
                    98.0,
                )
            )

            y = np.zeros(N_YEARS)
            y[0] = y0
            y[-1] = yN

            # Random walk between years + macro waves (creates dips/peaks like the original)
            for i in range(1, N_YEARS - 1):
                step = float(
                    RNG.normal(0.0, float(RNG.uniform(1.4, 3.8)))
                    + float(RNG.uniform(-2.2, 2.2))
                )
                y[i] = y[i - 1] + step

            # Blend endpoints softly so series doesn’t ignore yN
            bridge = np.linspace(0.0, 1.0, N_YEARS)
            smooth_end = (1.0 - bridge) * y[0] + bridge * yN
            mix = float(RNG.uniform(0.18, 0.42))
            y = (1.0 - mix) * y + mix * smooth_end

            # Multi-scale wobble (visible kinks at each year)
            y = y + float(RNG.uniform(2.0, 7.5)) * np.sin(
                T * np.pi * float(RNG.uniform(0.9, 2.6)) + float(RNG.uniform(0, 6.28))
            )
            y = y + float(RNG.uniform(1.5, 5.0)) * np.sin(
                T * 2 * np.pi * float(RNG.uniform(0.4, 1.1))
            )
            y = y + RNG.normal(0.0, float(RNG.uniform(0.45, 1.35)), N_YEARS)

            # Occasional “year shock” at an interior point
            if RNG.random() < 0.75:
                j = int(RNG.integers(1, N_YEARS - 1))
                y[j:] += float(RNG.normal(0, float(RNG.uniform(1.8, 4.5))))

            y = np.clip(y, 0.0, 100.0)
            panel_series.append([round(float(v), 2) for v in y])

        out.append(panel_series)

    return out


SERIES = build_series()


def line_style_for_selection(selected_age: int) -> tuple[list[str], list[float], list[int]]:
    colors: list[str] = []
    widths: list[float] = []
    sizes: list[int] = []
    for p in range(N_PANELS):
        for a in range(N_AGES):
            if a == selected_age:
                colors.append(ACCENT)
                widths.append(3.0)
                sizes.append(6)
            else:
                colors.append(GRAY_LINE)
                widths.append(1.25)
                sizes.append(3)
    return colors, widths, sizes


def annotations_for_selection(selected_age: int) -> list[dict]:
    anns: list[dict] = []
    for p in range(N_PANELS):
        xref, yref = _axis_xy(p)
        val = SERIES[p][selected_age][-1]
        anns.append(
            dict(
                xref=xref,
                yref=yref,
                x=YEARS[-1],
                y=val,
                text=f"{val:.1f}%",
                showarrow=False,
                xanchor="left",
                xshift=8,
                yshift=4,
                font=dict(color=ACCENT, size=12, family=FONT_UI),
            )
        )
    return anns


def build_figure(selected_age: int = DEFAULT_AGE_INDEX) -> go.Figure:
    colors, widths, sizes = line_style_for_selection(selected_age)

    fig = make_subplots(
        rows=4,
        cols=3,
        column_widths=[0.38, 0.24, 0.38],
        specs=[
            [{"type": "scatter"}, None, {"type": "scatter"}],
            [{"type": "scatter"}, None, {"type": "scatter"}],
            [{"type": "scatter"}, None, {"type": "scatter"}],
            [{"type": "scatter", "colspan": 3}, None, None],
        ],
        subplot_titles=[t for _, _, t in PANELS],
        vertical_spacing=0.11,
        horizontal_spacing=0.02,
    )

    ti = 0
    for p, (row, col, _) in enumerate(PANELS):
        for a in range(N_AGES):
            c = colors[ti]
            w = widths[ti]
            sz = sizes[ti]
            fig.add_trace(
                go.Scatter(
                    x=YEARS,
                    y=SERIES[p][a],
                    mode="lines+markers",
                    name=AGE_GROUPS[a],
                    legendgroup=AGE_GROUPS[a],
                    showlegend=False,
                    line=dict(color=c, width=w),
                    marker=dict(color=c, size=sz, line=dict(width=0)),
                    hovertemplate=(
                        f"{AGE_GROUPS[a]}<br>%{{x}} · %{{y:.1f}}%"
                        "<extra></extra>"
                    ),
                ),
                row=row,
                col=col,
            )
            ti += 1

    fig.for_each_annotation(
        lambda a: a.update(
            font=dict(color=TEXT, size=15, family=FONT_UI),
            xshift=0,
            yshift=-2,
        )
    )

    title_annotation_dicts = [_annotation_to_dict(a) for a in fig.layout.annotations]

    # Center strip: keep label clearly above the button stack (paper coords)
    select_age_hint = dict(
        xref="paper",
        yref="paper",
        x=0.5,
        y=0.78,
        xanchor="center",
        yanchor="bottom",
        text="SELECT AGE GROUP",
        showarrow=False,
        font=dict(color=TEXT, size=13, family=FONT_UI),
    )

    _y_common = dict(
        range=[0, 100],
        ticksuffix="%",
        dtick=20,
        title_text="",
        showgrid=True,
        gridcolor=GRID,
        gridwidth=1,
        zeroline=False,
        mirror=False,
    )
    _x_common = dict(
        tickmode="linear",
        dtick=1,
        range=[2018.7, 2024.3],
        title_text="",
        showgrid=False,
        zeroline=False,
        mirror=False,
    )

    # Axis policy (per your layout spec):
    # - Music (1,3) & Magazine (2,3): no axes at all
    # - Film (1,1) & Newspaper (2,1): Y only (no X)
    # - Information (3,1) & Other (3,3) & No subscription (4,*): X (+ Y on left column only)
    # - Other: no Y axis (inner right panel)
    _line = dict(linewidth=1, linecolor="rgba(255,255,255,0.22)")

    fig.update_yaxes(
        **_y_common,
        showticklabels=False,
        showline=True,
        **_line,
        visible=True,
        tickfont=dict(color=TEXT_MUTED, size=10, family=FONT_UI),
    )
    fig.update_xaxes(
        **_x_common,
        showticklabels=False,
        showline=True,
        **_line,
        visible=True,
        tickfont=dict(color=TEXT_MUTED, size=10, family=FONT_UI),
    )

    # Music & Magazine — hide both axes (traces only)
    fig.update_xaxes(visible=False, row=1, col=3)
    fig.update_yaxes(visible=False, row=1, col=3)
    fig.update_xaxes(visible=False, row=2, col=3)
    fig.update_yaxes(visible=False, row=2, col=3)

    # Film & Newspaper — keep Y, remove X
    fig.update_xaxes(visible=False, row=1, col=1)
    fig.update_xaxes(visible=False, row=2, col=1)

    # Other — X only (no Y spine/labels on inner right)
    fig.update_yaxes(visible=False, row=3, col=3)

    # Y tick labels: left column (Film, Newspaper, Information, No subscription)
    fig.update_yaxes(
        col=1,
        showticklabels=True,
        showline=True,
        **_line,
        visible=True,
        tickfont=dict(color=TEXT, size=10, family=FONT_UI),
    )

    # X tick labels & spines: Information, Other (row 3) and No subscription (row 4) only
    fig.update_xaxes(
        row=3,
        visible=True,
        showline=True,
        showticklabels=True,
        **_x_common,
        **_line,
        tickfont=dict(color=TEXT, size=10, family=FONT_UI),
    )
    fig.update_xaxes(
        row=4,
        visible=True,
        showline=True,
        showticklabels=True,
        **_x_common,
        **_line,
        tickfont=dict(color=TEXT, size=10, family=FONT_UI),
    )

    merged_annos = [select_age_hint] + title_annotation_dicts + annotations_for_selection(selected_age)

    # Leading newlines add vertical separation between stacked buttons (Plotly has no item gap)
    _btn_label = [AGE_GROUPS[0]] + [f"\n{g}" for g in AGE_GROUPS[1:]]

    buttons: list[dict] = []
    for a in range(N_AGES):
        c, w, sz = line_style_for_selection(a)
        merged_for_btn = [select_age_hint] + title_annotation_dicts + annotations_for_selection(a)
        buttons.append(
            dict(
                label=_btn_label[a],
                method="update",
                args=[
                    {
                        "line.color": c,
                        "line.width": w,
                        "marker.size": sz,
                        "marker.color": c,
                    },
                    {"annotations": merged_for_btn},
                ],
            )
        )

    fig.update_layout(
        title=dict(
            text=(
                "<b style='font-size:32px;letter-spacing:0.06em'>"
                "SUBSCRIPTIONS HELD BY BRITS"
                "</b><br>"
                '<span style="font-size:12px;font-weight:500;letter-spacing:0.12em;color:#b4b4bd">'
                "SHARE OF ADULTS BY SUBSCRIPTION TYPE — 2019–2024"
                "</span>"
            ),
            x=0.5,
            xanchor="center",
            y=0.97,
            yanchor="top",
            font=dict(size=32, color=TEXT, family=FONT_UI),
        ),
        font=dict(family=FONT_UI, color=TEXT),
        paper_bgcolor=BG_PAPER,
        plot_bgcolor=BG_PLOT,
        showlegend=False,
        margin=dict(t=118, l=52, r=44, b=68),
        height=920,
        width=1040,
        hoverlabel=dict(bgcolor=BG_PLOT, font_size=12, font_color=TEXT, font_family=FONT_UI),
        annotations=merged_annos,
        updatemenus=[
            dict(
                type="buttons",
                direction="down",
                x=0.5,
                y=0.565,
                xanchor="center",
                yanchor="top",
                showactive=True,
                active=selected_age,
                bgcolor="rgba(30,30,35,0.95)",
                bordercolor="rgba(255,255,255,0.2)",
                borderwidth=1,
                pad=dict(t=10, b=22, l=16, r=16),
                font=dict(color=TEXT, size=11, family=FONT_UI),
                buttons=buttons,
            )
        ],
    )

    return fig


fig = build_figure(DEFAULT_AGE_INDEX)
fig.show()
