"""
EcoSentinel — AI Remote Sensing Pipeline
=========================================
Self-contained Colab/Jupyter notebook demonstrating:
  1. Synthetic SAR + Optical data generation
  2. Lee Filter speckle reduction
  3. NDVI calculation
  4. Threshold-based anomaly detection + GeoJSON vectorization
  5. 4-panel scientific visualization

Install (Colab):
    !pip install numpy scipy matplotlib shapely rasterio -q
"""

# ── 0. Imports ────────────────────────────────────────────────────────────────
import json
import warnings
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.colors import LinearSegmentedColormap, Normalize
from scipy.ndimage import uniform_filter, median_filter
from shapely.geometry import shape, mapping
from shapely.ops import unary_union

warnings.filterwarnings("ignore")
np.random.seed(42)

# ── CONFIG ────────────────────────────────────────────────────────────────────
H, W        = 256, 256          # raster dimensions (pixels)
PIXEL_SIZE  = 10.0              # metres per pixel (10 m — Sentinel-2 native)
ORIGIN_LAT  = 25.50             # top-left corner (Northeast India)
ORIGIN_LON  = 91.25
ENL         = 4                 # Equivalent Number of Looks (Sentinel-1 IW)
LEE_WINDOW  = 7                 # Lee filter kernel size
NDVI_THRESH = 0.25              # below → disturbed vegetation
SAR_THRESH  = 0.30              # below (relative) → canopy loss / burn scar

print("=" * 60)
print("  EcoSentinel AI Pipeline — Remote Sensing Demo")
print("=" * 60)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 1 ─ SYNTHETIC DATA GENERATION
# ─────────────────────────────────────────────────────────────────────────────
print("\n[1/5] Generating synthetic imagery...")

# Coordinate grids
rows = np.linspace(ORIGIN_LAT, ORIGIN_LAT - (H * PIXEL_SIZE / 111_000), H)
cols = np.linspace(ORIGIN_LON, ORIGIN_LON + (W * PIXEL_SIZE / 111_000), W)
LON, LAT = np.meshgrid(cols, rows)

# ── 1a. SAR Backscatter (σ⁰ in linear scale, VV polarisation) ────────────────
# Smooth scene: dense forest (high σ⁰ ~0.6) + agriculture (~0.4) + bare (~0.2)
clean_sar = np.ones((H, W)) * 0.55

# Agriculture patch (centre-left)
clean_sar[80:160, 30:110]  = 0.38

# Disturbed / burn scar parcel (centre — our anomaly target)
clean_sar[90:155, 105:180] = 0.18

# Water body (low backscatter)
rr, cc = np.ogrid[:H, :W]
water_mask = (rr - 210)**2 + (cc - 210)**2 < 28**2
clean_sar[water_mask] = 0.06

# Smooth spatial structure
clean_sar = uniform_filter(clean_sar, size=12)

# Multiplicative speckle noise — Gamma distributed (ENL = 4)
speckle    = np.random.gamma(shape=ENL, scale=1.0 / ENL, size=(H, W))
noisy_sar  = clean_sar * speckle
noisy_sar  = np.clip(noisy_sar, 0, 1)

print(f"   SAR  — shape={noisy_sar.shape}, σ⁰ range=[{noisy_sar.min():.3f}, {noisy_sar.max():.3f}]")

# ── 1b. 4-band Optical Raster (Blue, Green, Red, NIR) ────────────────────────
# Reflectance values 0–1
def _smooth(arr, k=18):
    return uniform_filter(arr, size=k)

# Dense forest: high NIR, low Red
nir  = _smooth(np.random.uniform(0.55, 0.75, (H, W)))
red  = _smooth(np.random.uniform(0.06, 0.12, (H, W)))
grn  = _smooth(np.random.uniform(0.09, 0.18, (H, W)))
blu  = _smooth(np.random.uniform(0.04, 0.10, (H, W)))

# Agriculture patch
nir[80:160, 30:110]  = _smooth(np.random.uniform(0.40, 0.60, (80, 80)))
red[80:160, 30:110]  = _smooth(np.random.uniform(0.12, 0.20, (80, 80)))

# Disturbed / burn scar → low NIR, high Red (stressed / bare)
nir[90:155, 105:180] = _smooth(np.random.uniform(0.08, 0.18, (65, 75)))
red[90:155, 105:180] = _smooth(np.random.uniform(0.30, 0.48, (65, 75)))
grn[90:155, 105:180] = _smooth(np.random.uniform(0.20, 0.32, (65, 75)))
blu[90:155, 105:180] = _smooth(np.random.uniform(0.16, 0.26, (65, 75)))

# Water body (low reflectance all bands, slight blue dominance)
nir[water_mask] = np.random.uniform(0.02, 0.05, nir[water_mask].shape)
red[water_mask] = np.random.uniform(0.02, 0.06, red[water_mask].shape)
grn[water_mask] = np.random.uniform(0.04, 0.08, grn[water_mask].shape)
blu[water_mask] = np.random.uniform(0.06, 0.12, blu[water_mask].shape)

optical = np.stack([blu, grn, red, nir], axis=0)   # (4, H, W) — Band order: B,G,R,NIR
print(f"   Optical — shape={optical.shape}  bands=[Blue, Green, Red, NIR]")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 2 ─ RADAR SPECKLE FILTERING (Lee Filter)
# ─────────────────────────────────────────────────────────────────────────────
print("\n[2/5] Applying Lee speckle filter...")

def lee_filter(img: np.ndarray, window: int = 7, enl: int = 4) -> np.ndarray:
    """
    Simplified Lee Filter for SAR speckle reduction.

    Based on: Lee (1980) "Digital Image Enhancement and Noise Filtering
    by Use of Local Statistics", IEEE TPAMI.

    Formula:
        W      = Var_signal / (Var_signal + Var_noise)
        output = mean + W * (pixel − mean)
        Var_noise  = mean² / ENL
        Var_signal = max(0, local_var − Var_noise)
    """
    img    = img.astype(np.float64)
    mean   = uniform_filter(img,      size=window)
    mean_sq= uniform_filter(img ** 2, size=window)

    local_var  = mean_sq - mean ** 2
    noise_var  = (mean ** 2) / enl
    signal_var = np.maximum(local_var - noise_var, 0)

    W       = signal_var / (signal_var + noise_var + 1e-12)
    cleaned = mean + W * (img - mean)
    return np.clip(cleaned, 0, 1).astype(np.float32)

filtered_sar = lee_filter(noisy_sar, window=LEE_WINDOW, enl=ENL)

snr_before = noisy_sar.mean()   / (noisy_sar.std()   + 1e-9)
snr_after  = filtered_sar.mean()/ (filtered_sar.std() + 1e-9)
print(f"   Lee filter  window={LEE_WINDOW}×{LEE_WINDOW}, ENL={ENL}")
print(f"   SNR  before={snr_before:.2f}   after={snr_after:.2f}  (higher = less noise)")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 3 ─ VEGETATION INDEX (NDVI)
# ─────────────────────────────────────────────────────────────────────────────
print("\n[3/5] Calculating NDVI...")

NIR_band = optical[3]   # band index 3
RED_band = optical[2]   # band index 2

ndvi = (NIR_band - RED_band) / (NIR_band + RED_band + 1e-10)
ndvi = np.clip(ndvi, -1, 1)

print(f"   NDVI range  [{ndvi.min():.3f}, {ndvi.max():.3f}]")
print(f"   Dense veg   (NDVI > 0.5): {(ndvi > 0.5).sum()} px  ({(ndvi > 0.5).mean()*100:.1f}%)")
print(f"   Disturbed   (NDVI < 0.25): {(ndvi < 0.25).sum()} px  ({(ndvi < 0.25).mean()*100:.1f}%)")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 4 ─ ANOMALY DETECTION + VECTORIZATION
# ─────────────────────────────────────────────────────────────────────────────
print("\n[4/5] Anomaly detection & vectorization...")

# ── 4a. Threshold masks ───────────────────────────────────────────────────────
sar_norm        = (filtered_sar - filtered_sar.min()) / (filtered_sar.ptp() + 1e-9)
low_ndvi_mask   = ndvi        < NDVI_THRESH     # stressed / bare vegetation
low_sar_mask    = sar_norm    < SAR_THRESH      # canopy loss / burn signature
no_water_mask   = ~water_mask                   # exclude permanent water

# Combined anomaly: BOTH conditions must trigger (AND logic)
anomaly_mask    = (low_ndvi_mask & low_sar_mask & no_water_mask).astype(np.uint8)

# Light morphological cleanup using median filter (fills small holes)
anomaly_mask    = (median_filter(anomaly_mask.astype(float), size=5) > 0.4).astype(np.uint8)

print(f"   Anomaly pixels: {anomaly_mask.sum()}  ({anomaly_mask.mean()*100:.1f}% of scene)")

# ── 4b. Pixel → GeoJSON vectorization (rasterio.features.shapes) ─────────────
try:
    from rasterio.features import shapes
    from rasterio.transform import from_bounds

    transform = from_bounds(
        west=ORIGIN_LON,
        south=ORIGIN_LAT - (H * PIXEL_SIZE / 111_000),
        east=ORIGIN_LON  + (W * PIXEL_SIZE / 111_000),
        north=ORIGIN_LAT,
        width=W, height=H,
    )

    raw_shapes  = list(shapes(anomaly_mask, transform=transform))
    polygons    = [shape(geom) for geom, val in raw_shapes if int(val) == 1]
    merged_poly = unary_union(polygons)
    area_ha     = merged_poly.area * (111_000 ** 2) / 10_000   # degrees² → ha
    vectorizer  = "rasterio.features.shapes"

except ImportError:
    # Fallback: manual bounding-box polygon via Shapely
    from shapely.geometry import box
    ys, xs      = np.where(anomaly_mask == 1)
    if len(xs):
        lon_min = ORIGIN_LON  + xs.min() * PIXEL_SIZE / 111_000
        lon_max = ORIGIN_LON  + xs.max() * PIXEL_SIZE / 111_000
        lat_min = ORIGIN_LAT  - ys.max() * PIXEL_SIZE / 111_000
        lat_max = ORIGIN_LAT  - ys.min() * PIXEL_SIZE / 111_000
        merged_poly = box(lon_min, lat_min, lon_max, lat_max)
        area_ha     = merged_poly.area * (111_000 ** 2) / 10_000
    vectorizer  = "shapely.box (fallback)"

# ── 4c. GeoJSON output ────────────────────────────────────────────────────────
geojson_feature = {
    "type": "Feature",
    "properties": {
        "incident_id":    "INC-DEMO-0001",
        "incident_type":  "Canopy Loss / Burn Scar",
        "severity":       "Critical",
        "area_hectares":  round(float(area_ha), 2),
        "ndvi_threshold": NDVI_THRESH,
        "sar_threshold":  SAR_THRESH,
        "detected_by":    "EcoSentinel AI Pipeline v1.0",
        "pipeline_steps": ["SAR Speckle Filter (Lee)", "NDVI", "Dual-Threshold Mask"],
    },
    "geometry": mapping(merged_poly) if not merged_poly.is_empty else {"type": "Polygon", "coordinates": []},
}

print(f"   Vectorizer : {vectorizer}")
print(f"   Incident area (ha): {area_ha:.1f}")
print(f"   GeoJSON centroid: Lat {merged_poly.centroid.y:.4f}°N, Lon {merged_poly.centroid.x:.4f}°E")
print(f"\n   GeoJSON snippet:\n   {json.dumps(geojson_feature['properties'], indent=4)}")


# ─────────────────────────────────────────────────────────────────────────────
# STEP 5 ─ VISUALIZATION
# ─────────────────────────────────────────────────────────────────────────────
print("\n[5/5] Rendering 4-panel scientific figure...")

# ── Custom colormaps ──────────────────────────────────────────────────────────
ndvi_cmap = LinearSegmentedColormap.from_list(
    "ndvi",
    ["#8B0000", "#D2691E", "#F5DEB3", "#90EE90", "#006400"],
    N=256,
)
sar_cmap = LinearSegmentedColormap.from_list(
    "sar",
    ["#000814", "#1a3a5c", "#2e86ab", "#a8dadc", "#f1faee"],
    N=256,
)

plt.style.use("dark_background")
fig, axes = plt.subplots(
    1, 4,
    figsize=(22, 6),
    gridspec_kw={"wspace": 0.04},
)
fig.patch.set_facecolor("#070d1a")

PANEL_OPTS = dict(interpolation="bilinear")

# ── Panel A — Raw Noisy SAR ───────────────────────────────────────────────────
ax = axes[0]
im = ax.imshow(noisy_sar, cmap=sar_cmap, vmin=0, vmax=0.8, **PANEL_OPTS)
ax.set_title("(a) Raw SAR — VV Polarisation\nSentinel-1 IW (Speckled)", color="#a8dadc", fontsize=11, pad=10)
cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.02)
cb.set_label("σ⁰ Linear", color="#6b7280", fontsize=8)
cb.ax.yaxis.set_tick_params(color="#6b7280")
plt.setp(cb.ax.yaxis.get_ticklabels(), color="#6b7280", fontsize=7)
ax.text(5, 245, "Multiplicative\nGamma Speckle (ENL=4)", color="#a8dadc",
        fontsize=7, va="bottom",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#0d1526", edgecolor="#1e3050", alpha=0.85))

# ── Panel B — Lee-Filtered SAR ────────────────────────────────────────────────
ax = axes[1]
im = ax.imshow(filtered_sar, cmap=sar_cmap, vmin=0, vmax=0.8, **PANEL_OPTS)
ax.set_title(f"(b) Lee-Filtered SAR\n7×7 Kernel, ENL={ENL}", color="#a8dadc", fontsize=11, pad=10)
cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.02)
cb.set_label("σ⁰ Linear", color="#6b7280", fontsize=8)
cb.ax.yaxis.set_tick_params(color="#6b7280")
plt.setp(cb.ax.yaxis.get_ticklabels(), color="#6b7280", fontsize=7)
ax.text(5, 245, f"Speckle suppressed\nSNR: {snr_before:.1f} → {snr_after:.1f}", color="#a8dadc",
        fontsize=7, va="bottom",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#0d1526", edgecolor="#1e3050", alpha=0.85))

# ── Panel C — NDVI ────────────────────────────────────────────────────────────
ax = axes[2]
im = ax.imshow(ndvi, cmap=ndvi_cmap, vmin=-0.2, vmax=0.85, **PANEL_OPTS)
ax.set_title("(c) NDVI — Vegetation Health\n(NIR−Red)/(NIR+Red)", color="#90EE90", fontsize=11, pad=10)
cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.02)
cb.set_label("NDVI", color="#6b7280", fontsize=8)
cb.ax.yaxis.set_tick_params(color="#6b7280")
plt.setp(cb.ax.yaxis.get_ticklabels(), color="#6b7280", fontsize=7)
# Threshold indicator line on colorbar
cb_ax = cb.ax
norm  = Normalize(vmin=-0.2, vmax=0.85)
cb_ax.axhline(norm(NDVI_THRESH), color="#ef4444", lw=1.5, linestyle="--")
cb_ax.text(1.8, norm(NDVI_THRESH), f"  thr={NDVI_THRESH}", color="#ef4444",
           fontsize=7, va="center", transform=cb_ax.transAxes)

# Legend patches
patches = [
    mpatches.Patch(color="#006400", label="Dense Forest  (NDVI>0.5)"),
    mpatches.Patch(color="#F5DEB3", label="Agriculture"),
    mpatches.Patch(color="#8B0000", label="Disturbed / Bare  (NDVI<0.25)"),
]
ax.legend(handles=patches, loc="lower right", fontsize=6.5,
          facecolor="#0d1526", edgecolor="#1e3050", labelcolor="white")

# ── Panel D — Anomaly + Vector Polygon ────────────────────────────────────────
ax = axes[3]

# Base: false-colour RGB (NIR→R, Red→G, Green→B)
rgb_display = np.stack([
    np.clip(optical[3] * 1.2, 0, 1),   # NIR  → Red channel
    np.clip(optical[2] * 1.8, 0, 1),   # Red  → Green channel
    np.clip(optical[1] * 1.5, 0, 1),   # Green→ Blue channel
], axis=-1)
ax.imshow(rgb_display, **PANEL_OPTS)

# Anomaly overlay (semi-transparent red)
anomaly_rgba       = np.zeros((H, W, 4), dtype=float)
anomaly_rgba[..., 0] = 1.0
anomaly_rgba[..., 3] = anomaly_mask * 0.55
ax.imshow(anomaly_rgba, **PANEL_OPTS)

# Draw vectorized polygon boundary (pixel-space, re-project from geo coords)
def geo_to_px(lon_arr, lat_arr):
    px_x = (lon_arr - ORIGIN_LON) / (PIXEL_SIZE / 111_000)
    px_y = (ORIGIN_LAT - lat_arr) / (PIXEL_SIZE / 111_000)
    return px_x, px_y

if not merged_poly.is_empty:
    geom_type = merged_poly.geom_type
    polys_to_draw = list(merged_poly.geoms) if geom_type in ("MultiPolygon", "GeometryCollection") else [merged_poly]
    for poly in polys_to_draw:
        if poly.geom_type != "Polygon":
            continue
        ext_lon, ext_lat = np.array(poly.exterior.coords).T
        px_x, px_y       = geo_to_px(ext_lon, ext_lat)
        ax.plot(px_x, px_y, color="#ef4444", lw=2.0, zorder=5)
        # Centroid annotation
        cx, cy = geo_to_px(poly.centroid.x, poly.centroid.y)
        ax.annotate(
            f"⚠ INCIDENT\n{area_ha:.1f} ha",
            xy=(cx, cy), xytext=(cx + 18, cy - 20),
            color="#ef4444", fontsize=7.5, fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="#ef4444", lw=1.2),
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#0d1526", edgecolor="#ef4444", alpha=0.9),
            zorder=6,
        )

ax.set_title("(d) AI-Extracted Incident Polygon\nFalse-Colour NIR Composite + Anomaly Mask",
             color="#ef4444", fontsize=11, pad=10)

# Legend
p1 = mpatches.Patch(color="#ef4444", alpha=0.55, label=f"Anomaly mask (NDVI<{NDVI_THRESH} ∧ SAR<{SAR_THRESH})")
p2 = mpatches.Patch(facecolor="none", edgecolor="#ef4444", lw=2, label="Vectorized GeoJSON polygon")
ax.legend(handles=[p1, p2], loc="lower right", fontsize=6.5,
          facecolor="#0d1526", edgecolor="#1e3050", labelcolor="white")

# ── Common axis styling ────────────────────────────────────────────────────────
for i, ax in enumerate(axes):
    ax.set_xticks([])
    ax.set_yticks([])
    ax.tick_params(colors="#6b7280")
    for spine in ax.spines.values():
        spine.set_edgecolor("#1e3050")

    # Geo-coord labels on x-axis bottom
    lon_ticks = np.linspace(0, W, 5)
    lon_labels = [f"{ORIGIN_LON + t * PIXEL_SIZE / 111_000:.3f}°E" for t in lon_ticks]
    ax.set_xticks(lon_ticks)
    ax.set_xticklabels(lon_labels, fontsize=6, color="#6b7280", rotation=20)
    ax.tick_params(axis="x", length=3, color="#1e3050")

# ── Super title ────────────────────────────────────────────────────────────────
fig.suptitle(
    "EcoSentinel — AI Remote Sensing Pipeline  |  Synthetic Sentinel-1 SAR × Sentinel-2 Optical  |  Northeast India (~25.5°N, 91.25°E)",
    fontsize=12, color="#10b981", y=1.02,
    fontweight="bold",
)

plt.savefig("ecosentinel_pipeline.png", dpi=150, bbox_inches="tight",
            facecolor=fig.get_facecolor())
plt.show()
print("\n✅ Figure saved → ecosentinel_pipeline.png")


# ── Summary ────────────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("  PIPELINE SUMMARY")
print("=" * 60)
print(f"  Scene size        : {H}×{W} px @ {PIXEL_SIZE}m resolution")
print(f"  SAR (noisy) range : [{noisy_sar.min():.3f}, {noisy_sar.max():.3f}]")
print(f"  SAR (filtered) SNR: {snr_after:.2f}  (+{snr_after - snr_before:.2f} vs raw)")
print(f"  NDVI range        : [{ndvi.min():.3f}, {ndvi.max():.3f}]")
print(f"  Anomaly pixels    : {anomaly_mask.sum()} / {H*W}  ({anomaly_mask.mean()*100:.1f}%)")
print(f"  Incident area     : {area_ha:.1f} ha")
print(f"  Vector centroid   : {merged_poly.centroid.y:.4f}°N, {merged_poly.centroid.x:.4f}°E")
print(f"  GeoJSON type      : {merged_poly.geom_type}")
print("=" * 60)
