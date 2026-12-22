import argparse
import numpy as np
from hapiclient import hapi, hapitime2datetime

# This script downloads ephemeris data for the DSCOVR mission from two places:
# 1. CDAWeb (where s/c position values are embedded in the data, which is at 1 min cadence)
# 2. SSCWeb which has DSCOVR ephem data at 12 min cadence.
# It then prints out the position values from each dataset. It looks for the higher cadence
# dataset, and interpolates  the more coarse cadence to that finder cadence.
# Just for fun, it checks for large data gaps and will not interpolate across those,
# using FILL instead.
# It optionally shows a plot, than can be saved.

EARTH_RADIUS_KM = 6378.1
MAX_GAP_FACTOR = 1.5

# ------------------------------------------------------------
# Command-line arguments
# ------------------------------------------------------------

parser = argparse.ArgumentParser(
    description="Compare DSCOVR ephemeris data from two HAPI servers."
)

parser.add_argument(
    "--max-rows",
    type=int,
    default=None,
    help="Maximum number of rows to print in the comparison table."
)

parser.add_argument(
    "--to-plot",
    nargs="?",
    const="",
    default=None,
    metavar="PNG_FILE",
    help="Display a distance plot, or save it to the optional PNG filename."
)

args = parser.parse_args()

if args.max_rows is not None and args.max_rows < 0:
    parser.error("--max-rows must be non-negative.")

# ------------------------------------------------------------
# HAPI request parameters
# ------------------------------------------------------------

start       = '2021-10-25T00:00:00Z'
stop        = '2021-12-01T00:00:00Z'

server1     = 'https://hapi-server.org/servers/SSCWeb/hapi'
dataset1    = 'dscovr'
parameters1 = 'X_GSE,Y_GSE,Z_GSE'

server2     = 'https://cdaweb.gsfc.nasa.gov/hapi'
dataset2    = 'DSCOVR_ORBIT_PRE'
parameters2 = 'GSE_POS'

opts = {
    'logging': False,
    'usecache': True
}

# ------------------------------------------------------------
# Utility functions
# ------------------------------------------------------------

def get_position(data, meta, name):
    """Extract a position parameter and convert it to km."""

    param = next(
        p for p in meta['parameters'] if p['name'] == name
    )

    values = data[name].astype(float)
    fill = param.get('fill')

    if fill is not None:
        values[values == float(fill)] = np.nan

    units = np.asarray(param.get('units'))

    if np.all(units == 'km'):
        pass
    elif np.all(units == 'R_E'):
        values *= EARTH_RADIUS_KM
        print(f"Converting {name} from Earth radii to km.")
    else:
        raise ValueError(f"Unexpected units for {name}: {units}")

    return values


def get_cadence(seconds):
    """Return the median sampling interval in seconds."""

    if len(seconds) < 2:
        return np.inf

    intervals = np.diff(seconds)

    if np.any(intervals <= 0):
        raise ValueError("Timestamps are not strictly increasing.")

    return np.median(intervals)

def interpolate_position(
    target_times,
    source_times,
    source_pos,
    max_gap_seconds=None
):
    """Interpolate a three-component position array.

    Interpolated values spanning source intervals larger than
    max_gap_seconds are replaced with NaN.
    """

    # Perform the usual linear interpolation.
    result = np.column_stack([
        np.interp(
            target_times,
            source_times,
            source_pos[:, i],
            left=np.nan,
            right=np.nan
        )
        for i in range(3)
    ])

    if max_gap_seconds is None:
        return result

    # Find the index of the source record immediately at
    # or to the right of each target time.
    right = np.searchsorted(source_times, target_times)

    # Identify target times bounded by two source records.
    interior = (right > 0) & (right < len(source_times))
    indices = np.where(interior)[0]

    # Get the indices of the two bounding source records.
    r = right[indices]
    l = r - 1

    # Calculate the time interval between the bounding records.
    gaps = source_times[r] - source_times[l]

    # Identify target times that fall inside excessive gaps.
    # Preserve exact matches to original source timestamps.
    bad = (
        (gaps > max_gap_seconds)
        & (target_times[indices] != source_times[r])
    )

    # Replace all three position components with NaN.
    result[indices[bad], :] = np.nan

    return result


def format_cadence(cadence):
    """Format cadence in seconds and minutes."""

    if not np.isfinite(cadence):
        return "Unknown (fewer than two records)"

    return f"{cadence:g} seconds ({cadence / 60:g} minutes)"


# ------------------------------------------------------------
# Retrieve data from both HAPI servers
# ------------------------------------------------------------

data1, meta1 = hapi(
    server1, dataset1, parameters1, start, stop, **opts
)

data2, meta2 = hapi(
    server2, dataset2, parameters2, start, stop, **opts
)

if len(data1) == 0 or len(data2) == 0:
    raise ValueError("One or both servers returned no data.")

# ------------------------------------------------------------
# Convert HAPI times to Python datetime objects
# ------------------------------------------------------------

t1 = hapitime2datetime(data1['Time'])
t2 = hapitime2datetime(data2['Time'])

# ------------------------------------------------------------
# Extract position values in kilometers
# ------------------------------------------------------------

# SSCWeb returns three scalar parameters.
x1 = get_position(data1, meta1, 'X_GSE')
y1 = get_position(data1, meta1, 'Y_GSE')
z1 = get_position(data1, meta1, 'Z_GSE')

pos1 = np.column_stack((x1, y1, z1))

# CDAWeb returns a single vector parameter.
pos2 = get_position(data2, meta2, 'GSE_POS')

if pos1.shape != (len(t1), 3):
    raise ValueError(f"Unexpected SSCWeb position shape: {pos1.shape}")

if pos2.shape != (len(t2), 3):
    raise ValueError(f"Unexpected CDAWeb position shape: {pos2.shape}")

# ------------------------------------------------------------
# Convert datetime objects to elapsed seconds
# ------------------------------------------------------------

# Use a common time origin for both datasets.
t0 = min(t1[0], t2[0])

seconds1 = np.array([
    (t - t0).total_seconds() for t in t1
])

seconds2 = np.array([
    (t - t0).total_seconds() for t in t2
])

# ------------------------------------------------------------
# Determine the cadence of each dataset
# ------------------------------------------------------------

cadence1 = get_cadence(seconds1)
cadence2 = get_cadence(seconds2)

# ------------------------------------------------------------
# Select the finer time grid and interpolate the other dataset
# ------------------------------------------------------------
if cadence1 <= cadence2:

    # SSCWeb has the finer cadence.
    base_server = "SSCWeb"
    interp_server = "CDAWeb"

    base_times = t1
    pos1_aligned = pos1

    pos2_aligned = interpolate_position(
        seconds1,
        seconds2,
        pos2,
        max_gap_seconds=MAX_GAP_FACTOR * cadence2
    )

else:

    # CDAWeb has the finer cadence.
    base_server = "CDAWeb"
    interp_server = "SSCWeb"

    base_times = t2
    pos2_aligned = pos2

    pos1_aligned = interpolate_position(
        seconds2,
        seconds1,
        pos1,
        max_gap_seconds=MAX_GAP_FACTOR * cadence1
    )

# ------------------------------------------------------------
# Print cadence report
# ------------------------------------------------------------

print("\nCadence report")
print("=" * 65)

print(f"SSCWeb dataset:        {dataset1}")
print(f"SSCWeb records:        {len(t1):,}")
print(f"SSCWeb cadence:        {format_cadence(cadence1)}")

print()

print(f"CDAWeb dataset:        {dataset2}")
print(f"CDAWeb records:        {len(t2):,}")
print(f"CDAWeb cadence:        {format_cadence(cadence2)}")

print()

print(f"Reference time grid:   {base_server}")
print(f"Interpolated dataset:  {interp_server}")
print(f"Reference records:     {len(base_times):,}")

if cadence1 == cadence2:
    print("Cadences are equal; SSCWeb selected as the reference.")

print("=" * 65)

# ------------------------------------------------------------
# Calculate position differences
# ------------------------------------------------------------

# Always calculate CDAWeb minus SSCWeb, regardless of
# which dataset provides the reference timestamps.

diff = pos2_aligned - pos1_aligned

diff_mag = np.linalg.norm(diff, axis=1)

# Identify records for which both positions are valid.

valid = (
    np.isfinite(pos1_aligned).all(axis=1)
    & np.isfinite(pos2_aligned).all(axis=1)
)

valid_indices = np.where(valid)[0]

# ------------------------------------------------------------
# Determine which rows to print
# ------------------------------------------------------------

if args.max_rows is None:
    print_indices = valid_indices
else:
    print_indices = valid_indices[:args.max_rows]

# ------------------------------------------------------------
# Print comparison table
# ------------------------------------------------------------

print("\nAll positions and differences are in km.")
print("Differences are CDAWeb minus SSCWeb.")
print(f"Showing {len(print_indices):,} of "
      f"{len(valid_indices):,} comparable records.\n")

print(
    f"{'Time (UTC)':<32}"
    f"{'SSC_X':>13}"
    f"{'SSC_Y':>13}"
    f"{'SSC_Z':>13}"
    f"{'CDA_X':>13}"
    f"{'CDA_Y':>13}"
    f"{'CDA_Z':>13}"
    f"{'Diff_X':>12}"
    f"{'Diff_Y':>12}"
    f"{'Diff_Z':>12}"
    f"{'Diff_Mag':>12}"
)

print("-" * 158)

for i in print_indices:

    print(
        f"{base_times[i].isoformat():<32}"
        f"{pos1_aligned[i, 0]:13.2f}"
        f"{pos1_aligned[i, 1]:13.2f}"
        f"{pos1_aligned[i, 2]:13.2f}"
        f"{pos2_aligned[i, 0]:13.2f}"
        f"{pos2_aligned[i, 1]:13.2f}"
        f"{pos2_aligned[i, 2]:13.2f}"
        f"{diff[i, 0]:12.2f}"
        f"{diff[i, 1]:12.2f}"
        f"{diff[i, 2]:12.2f}"
        f"{diff_mag[i]:12.2f}"
    )

# ------------------------------------------------------------
# Print summary statistics using ALL comparable records
# ------------------------------------------------------------

print("\nSummary of position differences (km)")
print("=" * 68)

print(f"Comparable records: {np.count_nonzero(valid):,}")
print(f"Excluded records:   {np.count_nonzero(~valid):,}")

if np.any(valid):

    print(
        f"\n{'Statistic':<20}"
        f"{'X':>12}"
        f"{'Y':>12}"
        f"{'Z':>12}"
        f"{'Magnitude':>12}"
    )

    differences = np.column_stack((diff, diff_mag))
    differences = differences[valid]

    stats = {
        'Mean': np.mean(differences, axis=0),
        'Std. deviation': np.std(differences, axis=0),
        'RMS': np.sqrt(np.mean(differences**2, axis=0)),
        'Maximum absolute': np.max(np.abs(differences), axis=0)
    }

    for name, values in stats.items():
        print(
            f"{name:<20}"
            + "".join(f"{v:12.3f}" for v in values)
        )

else:
    print("No valid position comparisons were available.")

# ------------------------------------------------------------
# Plot position difference over the full time range (optional)
# ------------------------------------------------------------


if args.to_plot is not None:
    if not np.any(valid):
        print("No valid position comparisons to plot.")
    else:
        import matplotlib

        # Use a non-interactive backend when saving to a file.
        if args.to_plot:
            matplotlib.use("Agg")

        import matplotlib.pyplot as plt
        import matplotlib.dates as mdates

        # Keep the full time array; NaN values produce breaks in the line.
        # Do not use print_indices, which may be limited by --max-rows.
        distance = np.where(valid & np.isfinite(diff_mag), diff_mag, np.nan)

        fig, ax = plt.subplots(figsize=(12, 5), layout="constrained")
        ax.plot(base_times, distance, linewidth=0.9)
        ax.set_title("DSCOVR: SSCWeb vs. CDAWeb position difference")
        ax.set_xlabel("Time (UTC)")
        ax.set_ylabel("Euclidean distance (km)")
        ax.grid(True, alpha=0.3)

        locator = mdates.AutoDateLocator(tz="UTC")
        ax.xaxis.set_major_locator(locator)
        ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator, tz="UTC"))
        if len(base_times) > 1:
            ax.set_xlim(base_times[0], base_times[-1])

        if args.to_plot:
            filename = args.to_plot
            if not filename.lower().endswith(".png"):
                filename += ".png"
            fig.savefig(filename, dpi=150, format="png")
            print(f"Plot saved to {filename}")
            plt.close(fig)
        else:
            plt.show()

