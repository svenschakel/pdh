from itertools import product
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np

# --- 1. Hardware & Frame Configuration ---
NB_LDR = 12
N_FACES = 4
LDR_PER_FACE = NB_LDR // N_FACES  # 3 LDRs per face (12 // 4 = 3)

# Outward unit normal vectors of the 4 faces in the ORIGINAL reference frame.
# Replace these with your actual 4 face normals (unit length).
face_normals = np.array(
    [
        [1.0, 0.0, 0.0],   # Face 1: +X
        [0.0, 1.0, 0.0],   # Face 2: +Y
        [0.0, 0.0, 1.0],   # Face 3: +Z
        [-1.0, 0.0, 0.0],  # Face 4: -X (example 4th face)
    ],
    dtype=float,
)
# Ensure each normal vector has unit norm
face_normals = face_normals / np.linalg.norm(face_normals, axis=1, keepdims=True)


# --- 2. Per-Face Inclination Function ---
def incidence_per_face(data_ldr, s_min, s_max):
    """
    data_ldr, s_min, s_max: arrays of the same shape (one value per LDR on the face).
    Returns the incidence angle theta_i in degrees.
    """
    data_ldr = np.asarray(data_ldr, dtype=float)
    s_min = np.asarray(s_min, dtype=float)
    s_max = np.asarray(s_max, dtype=float)

    if np.any(s_max <= s_min):
        raise ValueError("Each s_max must be strictly greater than its s_min.")

    # Normalise each LDR with its own calibration (element-wise)
    s_norm_each = (data_ldr - s_min) / (s_max - s_min)
    s_norm_each = np.clip(s_norm_each, 0.0, 1.0)

    # Then average the 3 normalised values
    s_norm = float(np.mean(s_norm_each))

    return float(np.degrees(np.arccos(s_norm)))


# --- 3. Reconstruct 3D Sun Vector in Original Frame ---
def compute_sun_vector_3d(face_angles_deg, normals):
   
    angles_rad = np.radians(np.asarray(face_angles_deg, dtype=float))
    # Only faces with theta < 90 deg have a positive sun projection
    cos_theta = np.maximum(0.0, np.cos(angles_rad))
    # We know that n_i.s_sun = cos(theta_i) for each face
    s_sun_face_1 = cos_theta[0] * normals[0]  # +X face -> [cos_0, 0, 0]
    s_sun_face_2 = cos_theta[1] * normals[1]  # +Y face -> [0, cos_1, 0]
    s_sun_face_3 = cos_theta[2] * normals[2]  # +Z face -> [0, 0, cos_2]
    s_sun_face_4 = cos_theta[3] * normals[3]  # -X face -> [-cos_3, 0, 0]
    s_sun_vector = s_sun_face_1 + s_sun_face_2 + s_sun_face_3 + s_sun_face_4
    norm = np.linalg.norm(s_sun_vector)
    if norm < 1e-9:
        return np.array([0.0, 0.0, 0.0])  # No sun / below detection threshold

    return s_sun_vector / norm


def _add_box(ax, x_range, y_range, z_range, facecolor, edgecolor="black", alpha=0.35, label=None):
    """Trace un pavé droit 3D à partir des intervalles x, y et z."""
    x0, x1 = x_range
    y0, y1 = y_range
    z0, z1 = z_range

    p = np.array([
        [x0, y0, z0],  # 0
        [x1, y0, z0],  # 1
        [x1, y1, z0],  # 2
        [x0, y1, z0],  # 3
        [x0, y0, z1],  # 4
        [x1, y0, z1],  # 5
        [x1, y1, z1],  # 6
        [x0, y1, z1],  # 7
    ])

    quads = [
        [p[0], p[1], p[5], p[4]],  # face -Y
        [p[2], p[3], p[7], p[6]],  # face +Y
        [p[0], p[3], p[7], p[4]],  # face -X
        [p[1], p[2], p[6], p[5]],  # face +X
        [p[0], p[1], p[2], p[3]],  # face -Z
        [p[4], p[5], p[6], p[7]],  # face +Z
    ]

    poly = Poly3DCollection(
        quads,
        facecolors=facecolor,
        edgecolors=edgecolor,
        linewidths=1.0,
        alpha=alpha,
        label=label,
    )
    ax.add_collection3d(poly)


def _draw_satellite_and_sensor(ax):
    
    x_thick = (-0.5*0.5, 0.5*0.5)  

    sat_z = (-0.5*2*0.5, 0.22)
    sat_y = (-1, 0.22)
    _add_box(
        ax,
        x_range=x_thick,
        y_range=sat_y,
        z_range=sat_z,
        facecolor="lightgray",
        edgecolor="dimgray",
        alpha=0.25,
        label="Satellite",
    )

    # 2. Sun sensor centré sur l'origine (0, 0, 0), dans l'angle haut-droit en vue (X, Y)
    _add_box(
        ax,
        x_range=x_thick,
        y_range=(-0.22, 0.22),
        z_range=(-0.22, 0.22),
        facecolor="gold",
        edgecolor="darkgoldenrod",
        alpha=0.75,
        label="Sun Sensor",
    )
    ax.text(0.25, 0.25, 0.55, "Sun Sensor (0,0,0)", color="darkgoldenrod", fontsize=9, fontweight="bold")

    # 3. Panneaux solaires à gauche (-X) du satellite
    _add_box(
        ax,
        x_range=(0.5*-0.5, -1.15),
        y_range=(-0.75, -0.5),
        z_range=(-0.02, 0.02),
        facecolor="royalblue",
        edgecolor="navy",
        alpha=0.6,
        label="Solar Pannel",
    )
    _add_box(
        ax,
        x_range=(0.5*0.5, 1.15),
        y_range=(-0.75, -0.5),
        z_range=(-0.02, 0.02),
        facecolor="royalblue",
        edgecolor="navy",
        alpha=0.6,
    )


def plot_sun_vector_3d(sun_vec, normals=None):
    fig = plt.figure(figsize=(8.5, 8.5))
    ax = fig.add_subplot(111, projection="3d")
    origin = np.zeros(3)  
    _draw_satellite_and_sensor(ax)

   
    axis_len = 1.35
    ax.quiver(*origin, axis_len, 0, 0, color="crimson", linewidth=2, arrow_length_ratio=0.1)
    ax.quiver(*origin, 0, axis_len, 0, color="forestgreen", linewidth=2, arrow_length_ratio=0.1)
    ax.quiver(*origin, 0, 0, axis_len, color="royalblue", linewidth=2, arrow_length_ratio=0.1)

    ax.text(1.42, 0.0, 0.0, "X", color="crimson", fontsize=11, fontweight="bold")
    ax.text(0.0, 1.42, 0.0, "Y", color="forestgreen", fontsize=11, fontweight="bold")
    ax.text(0.0, 0.0, 1.42, "Z", color="royalblue", fontsize=11, fontweight="bold")

   
    if normals is not None:
        for idx, n in enumerate(normals, start=1):
            n = np.asarray(n, dtype=float)
            ax.quiver(*origin, *n, color="gray", linestyle="--", linewidth=1.1, alpha=0.65)
            ax.text(*(n * 1.08), f"F{idx}", color="dimgray", fontsize=9)

    
    sun_vec = np.asarray(sun_vec, dtype=float)
    if np.linalg.norm(sun_vec) > 1e-9:
        ax.quiver(
            *origin,
            *sun_vec,
            color="darkorange",
            linewidth=3,
            arrow_length_ratio=0.14,
            label="Sun vector 3D",
        )
        ax.scatter(*sun_vec, color="orangered", s=55)

   
    ax.view_init(elev=25, azim=-75)

    ax.set_xlim([-2.15, 1.45])
    ax.set_ylim([-1.35, 1.45])
    ax.set_zlim([-1.1, 1.2])
    ax.set_box_aspect([3.6, 2.8, 2.3])
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z")
    ax.set_title("Satellite, Sun Sensor & Sun vector 3D")
    handles, labels = ax.get_legend_handles_labels()
    unique = dict(zip(labels, handles))
    ax.legend(unique.values(), unique.keys(), loc="upper left")
    lim = 2.2
    ax.set_xlim([-lim, lim])
    ax.set_ylim([-lim, lim])
    ax.set_zlim([-lim, lim])
    ax.set_box_aspect([1, 1, 1])
    plt.tight_layout()
    plt.show()



def simulate_ldr_readings(
    sun_vec_true,
    normals,
    ldr_per_face,
    s_min=80.0,
    s_max=850.0,
    noise_std=8.0,
    ldr_spread_std=0.04,
    nonlinearity=0.85,
    rng=None,
):
    """
    Génère des valeurs ADC simulées (0..1023) de forme (N_FACES, ldr_per_face)
    à partir d'un vecteur soleil unitaire vrai dans le repère d'origine.
    """
    if rng is None:
        rng = np.random.default_rng()

    sun_norm = np.linalg.norm(sun_vec_true)
    if sun_norm < 1e-9:
        s_dir = np.zeros(3)
    else:
        s_dir = np.asarray(sun_vec_true, dtype=float) / sun_norm

    readings = np.zeros((len(normals), ldr_per_face), dtype=float)

    for i, n in enumerate(normals):
        # Projection du soleil sur la normale sortante de la face i
        cos_proj = max(0.0, float(np.dot(s_dir, n)))

        # Légère non-linéarité typique d'une LDR calibrée
        effective_response = cos_proj ** nonlinearity

        # Valeur moyenne attendue sur la face
        expected_adc = s_min + effective_response * (s_max - s_min)

        # Légère dispersion entre LDR d'une même face + bruit ADC
        per_ldr_factor = 1.0 + rng.normal(0.0, ldr_spread_std, size=ldr_per_face)
        adc_noise = rng.normal(0.0, noise_std, size=ldr_per_face)

        face_adc = (expected_adc - s_min) * per_ldr_factor + s_min + adc_noise
        readings[i] = np.clip(np.round(face_adc), 0.0, 1023.0)

    return readings

# --- 5. Example Run with Sample ADC Data (0..1023) ---
if __name__ == "__main__":
    # One s_min and one s_max per LDR, same shape as ldr_readings (4 faces x 3 LDRs)
    s_min = np.array([
        [78, 82, 80],   # Face 1 (+X)
        [75, 85, 81],   # Face 2 (+Y)
        [80, 79, 83],   # Face 3 (+Z)
        [77, 84, 80],   # Face 4 (-X)
    ], dtype=float)

    s_max = np.array([
        [845, 860, 850],
        [840, 855, 848],
        [850, 842, 865],
        [852, 849, 858],
    ], dtype=float)

    ldr_readings = np.array([...])  # unchanged

    face_angles = [
        incidence_per_face(ldr_readings[i], s_min[i], s_max[i])
        for i in range(N_FACES)
    ]
    sun_vector = compute_sun_vector_3d(face_angles, face_normals)

    for i, angle in enumerate(face_angles, start=1):
        print(f"Face {i} inclination: {angle:.2f} deg")
    print(f"Reconstructed 3D sun vector: [{sun_vector[0]:.3f}, {sun_vector[1]:.3f}, {sun_vector[2]:.3f}]")

    plot_sun_vector_3d(sun_vector, face_normals)


