"""Build the self-contained Lab 11 notebook from its NumPy companion.

The photographic RGB sample is embedded so a downloaded notebook runs offline.
Run this after changing simulator/surface_calibration.py or the lab narrative.
"""
from pathlib import Path
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
cells = []


def md(text):
    cells.append(nbf.v4.new_markdown_cell(text.strip()))


def code(text):
    cells.append(nbf.v4.new_code_cell(text.strip()))


md(r"""
# Lab 11 — Surface Memory and Distance Calibration

A robot's wheels turn at the same rate on ordinary flooring and on a carpet, but the
robot travels less distance when the wheels slip. Can it remember the calibration
for a familiar surface and use that experience on its next traversal?

This lab supplies the **experimental environment and a traditional Bayesian baseline
with persistent memory**. The associative neural learning method will be added later.
Both methods can eventually receive the same observations and use the same speed-cell
readout. No associative-learning result is supplied in this version.

The speed-cell-like rate code continues [Lab 10](speed_cells.ipynb), inspired by
speed-related activity reported by Kropff et al. [[1]](#surface-lab-ref-1). A Gaussian
state estimator carries calibration parameters and their uncertainty forward, using
Kalman's prediction-and-correction framework [[2]](#surface-lab-ref-2). Sensor-based
odometry calibration has a long robotics history, including Roy and Thrun's work
[[3]](#surface-lab-ref-3); the small filter here is an original teaching implementation,
not a reproduction of that paper's algorithm.

**Run All** requires NumPy and Matplotlib. The notebook embeds its model and a small
RGB sample of the photographic carpet, so it does not download data while running.
""")

md(r"""
(lab-11-surface-calibration)=
## 1. Explore the corridor

[Open the full-width Lab 11](https://an-hongyu.github.io/Introduction-to-Neuromorphic-Embodied-AI/surface-calibration-interactive.html).

~~~{iframe} /Introduction-to-Neuromorphic-Embodied-AI/surface-calibration-interactive.html
:label: surface-calibration-live
:class: surface-calibration-playground
:title: Lab 11: surface memory and distance calibration
:width: 100%
~~~

The browser experiment uses the **Carpet 015** color texture from ambientCG: a red
surface captured by photogrammetry, released under CC0 [[4]](#surface-lab-ref-4).
Pixel samples from that image enter a fixed appearance detector. The detector does
not receive the simulator's carpet label. Its color and texture rules are supplied
in advance; they are not the associative calibration method proposed for later work.

1. Run the learning and recall traversals with the default settings. During learning,
   the LiDAR reference is available. Watch the carpet gain move away from its prior.
2. Select recall. By default, the reference is off. The remembered baseline and the
   reset-memory control receive exactly the same wheel and camera observations.
3. Compare their speed-cell distance errors. Clear memory and repeat, or change the
   noise and rerun with a recorded seed.

Playback animates calculated simulation samples. It does not generate decorative
curves or drive the robot from the estimated position. There is one physical
trajectory per traversal, shared by all estimators.
""")

md(r"""
## 2. World, sensors, and what the estimator may know

| Quantity | Default and role |
|---|---|
| Corridor | 12 m long, 2 m wide; fixed forward heading |
| Start and finish | Known start fixture at $x=1$ m; finish at $x=11$ m |
| Carpet | $4\leq x<7$ m; a 3 m region along the corridor |
| Ground / wheel gain | Ordinary floor: 1.00; carpet: 0.70 |
| Wheel odometry | Noisy wheel-derived speed, not chassis displacement |
| LiDAR | A noisy range to the visible end wall, sampled at 4 Hz |
| Camera | A small downward patch at the wheel-contact region |
| Speed population | Twelve specified linear rate units; no plasticity |

The scene has a known end wall and a known forward heading. A front range therefore
constrains longitudinal position. Two parallel side walls alone would not supply
that distance reference. The sensor origin is at the robot's modeled center.

Each traversal moves forward from the same fixture. Between traversals, the simulator
places the robot back at that fixture; it does not simulate a return journey. Because
movement is one-way, distance from the start equals displacement along the corridor.
If backward travel is added later, signed position and total path length must be
handled separately.

Unlike Lab 10's synthetic tuning example, **this lab never calculates the estimator's
input speed from the true chassis positions**. True position is used to simulate
the world and sensors and to score estimates. It is not a filter observation.
""")

md(r"""
## 3. Stable slip and fresh random errors

Let $w_t$ be wheel-derived speed before measurement error, and let $c_t$ denote the
physical contact surface. The simulator generates

$$
v_t=\max(0,g_{c_t}w_t+\epsilon^{\mathrm{slip}}_t),\qquad
u_t=w_t+\epsilon^{\mathrm{odo}}_t,\qquad
\rho_t=L-x_t+\epsilon^{\mathrm{lidar}}_t.
$$

The gains $g_{\mathrm{floor}}$ and $g_{\mathrm{carpet}}$ remain fixed during an
experiment. A gain of 0.70 means that 1 m of wheel travel produces approximately
0.70 m of ground travel on that surface. The camera supplies the **observed context**
used to select a calibration; it does not reveal the true gain.

Noise has fixed statistics but new random samples. The default standard deviations
are 0.025 m/s for wheel odometry, 0.020 m/s for the slip fluctuation, and 0.040 m for
LiDAR range. These are declared teaching parameters. They do not describe the
physical properties of the photographed carpet. The baseline assumes the configured
noise variances are known; **it learns the two gains, not the noise variances**.

The physical speed is bounded below by zero to keep this experiment one-way. At
very low wheel speed or large noise, that rectification makes the motion distribution
non-Gaussian. The Gaussian baseline is then only an approximation. The final sample
is stopped at the end fixture; it does not teach the filter a fictitious new gain.

The physical simulation, odometry, and range sensing use separate random streams.
The photographic camera in this initial version has no added image noise. Changing
an estimator does not change its observations. Python and
JavaScript use their own seeded generators; they reproduce their own runs, while
fixed-observation replay checks the shared estimator equations.
""")

md(r"""
## 4. A Bayesian baseline that keeps its calibration

The estimator maintains a Gaussian approximation over

$$
\mathbf{s}_t=
\begin{bmatrix}d_t&g_{\mathrm{floor}}&g_{\mathrm{carpet}}\end{bmatrix}^{\mathsf T},
\qquad
p(\mathbf{s}_t\mid\text{observations})\approx
\mathcal{N}(\boldsymbol\mu_t,P_t).
$$

Here $d=x-x_{\mathrm{start}}$ is displacement from the start fixture. Both gain priors
have mean 1 and standard deviation 0.20. For a confidently identified surface $c$,
prediction uses the current remembered gain:

$$
\widehat v_t^-=\widehat g_{c,t-1}u_t,\qquad
\widehat d_t^-=\widehat d_{t-1}+\widehat v_t^-\Delta t,
\qquad P_t^-=F_tP_{t-1}F_t^{\mathsf T}+Q_t.
$$

The distance row of $F$ contains $u_t\Delta t$ in the column for the selected gain.
This creates a position–gain covariance: a later range innovation can then correct
the inferred gain. For independent per-sample velocity errors, the leading process
variance is

$$
Q_{dd}=\left(\widehat g_c^{\,2}\sigma_{\mathrm{odo}}^2+
\sigma_{\mathrm{slip}}^2\right)\Delta t^2.
$$

The full state covariance propagates uncertainty in the gains, while ambiguous
context intervals receive additional process uncertainty. These standard deviations
are per sample, so the time factor is
$\Delta t^2$, not the $\Delta t$ appropriate to a continuous diffusion density.

A new range measurement gives $z=L-x_{\mathrm{start}}-\rho$ and $H=[1,0,0]$:

$$
K_t=P_t^-H^{\mathsf T}(HP_t^-H^{\mathsf T}+R)^{-1},\qquad
\boldsymbol\mu_t=\boldsymbol\mu_t^-+K_t(z_t-H\boldsymbol\mu_t^-).
$$

Covariance uses the Joseph update. Mixed or unreliable camera patches do not update
stored surface gains through a stale position–gain correlation. The code specifies
the boundary guard and fallback behavior. This is an approximate Gaussian Bayesian
baseline with a fixed perception front end, not exact inference for arbitrary visual
ambiguity or an implementation of SLAM.

At the next traversal, the known start fixture resets $d$ and its cross-covariances.
The complete **gain mean and gain covariance block** are retained. The reset-memory
control instead starts with the original gain prior. When LiDAR is off, no new
independent evidence is available to learn a gain: existing memory can be used, but
its uncertainty must not shrink just because the robot continues to move.
""")

md(r"""
## 5. Speed cells represent corrected speed; integration measures distance

For rate unit $i$, the specified encoding and population decoder are

$$
r_i=b_i+k_i\max(0,\widehat v^-),\qquad
\widehat v_{\mathrm{cells}}=
\max\left(0,\frac{\sum_i k_i(r_i-b_i)}{\sum_i k_i^2}\right),
\qquad
\widehat D_{t+1}=\widehat D_t+\widehat v_{\mathrm{cells},t}\Delta t.
$$

The twelve units have $b_i=2+0.25i$ Hz and $k_i=22+4i$ Hz/(m/s), for $i=0,\ldots,11$.
This deterministic rate code
decodes its input exactly within floating-point precision. It does not supply extra
information, denoise the signal, or learn the surface calibration. The Bayes baseline
currently supplies that calibration; a later associative method can supply its own
corrected speed through the same readout.

Two outputs must remain distinct:

- **Speed-cell integrated distance:** uses the predictive speed, recorded before the
  current LiDAR update. A position correction never jumps this accumulated distance.
- **Bayesian fused distance:** the filter's position state, which can jump when LiDAR
  corrects it. Its covariance describes this state, not the separate accumulated
  speed-cell distance.

The recall comparison primarily uses the first output. This asks whether remembered
calibration improves motion integration when the external reference is absent.
Rectifying a noisy speed near zero can introduce positive integration bias; no
ground-truth correction removes that effect from the rate-code result.
""")

code("""
import base64
import zlib
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams.update({"figure.dpi": 120, "axes.spines.top": False,
                     "axes.spines.right": False, "font.size": 10})
""")

md("""
### Complete editable NumPy implementation

The following cell is the companion's source, embedded so this notebook remains
standalone. The browser version implements the same model in JavaScript. Keep the
world/sensor generator separate from `SurfaceEKF`: the latter receives observation
packets and declared sensor settings, never ground-truth positions or slip gains.
""")
code((ROOT / "simulator" / "surface_calibration.py").read_text())

md("""
## 6. Run the learning and recall traversals

Adjust the configuration below and select **Run All**. Start each independent
comparison from a new memory. The `recall` trial reuses the memory learned by the
`learning` trial; its reset control receives the same observations with empty memory.
""")

code("""
# These are the settings to edit for a new experiment.
experiment_config = dict(DEFAULTS)
experiment_config.update({
    "seed": 7,
    "carpetGain": 0.70,
    "odoSigma": 0.025,
    "slipSigma": 0.020,
    "lidarSigma": 0.040,
    "recallRange": False,
})
result = run_experiment(experiment_config, texture=CARPET_RGB)
learning = result["trials"]["learning"]
recall = result["trials"]["recall"]
print("Learning memory:", learning["endMemory"])
print("Recall metrics:", recall["metrics"])
""")

code("""
fig, axes = plt.subplots(2, 2, figsize=(12, 7.5), constrained_layout=True)
for column, (name, trial) in enumerate((("Learning: LiDAR on", learning),
                                       ("Recall: retained vs reset memory", recall))):
    t = trial["t"]
    true = trial["trueDistance"]
    ax = axes[0, column]
    ax.plot(t, true, color="#263b4f", lw=2, label="Ground truth (scoring only)")
    ax.plot(t, trial["rawDistance"], color="#b65b35", label="Raw wheel integration")
    ax.plot(t, trial["cellDistance"], color="#147c7a", label="Bayes → speed cells")
    if column:
        ax.plot(t, trial["resetCellDistance"], color="#8b73b8", ls="--", label="Reset memory → speed cells")
    ax.set(title=name, ylabel="Distance from start (m)")
    ax.legend(fontsize=8)
    ax.grid(alpha=.18)
    ax = axes[1, column]
    ax.axhline(0, color="#263b4f", lw=.8)
    ax.plot(t, trial["rawDistance"] - true, color="#b65b35", label="Raw")
    ax.plot(t, trial["cellDistance"] - true, color="#147c7a", label="Remembered Bayes")
    if column:
        ax.plot(t, trial["resetCellDistance"] - true, color="#8b73b8", ls="--", label="Reset Bayes")
    ax.set(xlabel="Time (s)", ylabel="Integrated distance error (m)")
    ax.grid(alpha=.18)
    carpet = (trial["trueX"] >= experiment_config["carpetStart"]) & (trial["trueX"] < experiment_config["carpetEnd"])
    if np.any(carpet):
        for a in axes[:, column]:
            a.axvspan(t[carpet][0], t[carpet][-1], color="#a75545", alpha=.10)
fig.suptitle("One physical traversal and shared observations per comparison; shaded interval = carpet")
plt.show()
""")

code("""
fig, axes = plt.subplots(1, 3, figsize=(13, 3.8), constrained_layout=True)
for label, mean_key, sd_key, color, truth in [
    ("Floor", "gainFloor", "sdFloor", "#597c91", experiment_config["floorGain"]),
    ("Carpet", "gainCarpet", "sdCarpet", "#a75545", experiment_config["carpetGain"]),
]:
    mu, sd, t = learning[mean_key], learning[sd_key], learning["t"]
    axes[0].plot(t, mu, color=color, label=label)
    axes[0].fill_between(t, mu - 1.96*sd, mu + 1.96*sd, color=color, alpha=.15)
    axes[0].axhline(truth, color=color, ls=":", lw=1)
axes[0].set(title="Learning: posterior gain", xlabel="Time (s)", ylabel="Ground / wheel gain")
axes[0].legend()
axes[0].grid(alpha=.18)
v = np.linspace(0, .8, 100)
rates = np.asarray([speed_encode(float(s)) for s in v])
for i in range(rates.shape[1]):
    axes[1].plot(v, rates[:, i], alpha=.6)
axes[1].set(title="Specified speed-cell rate population", xlabel="Encoded speed (m/s)", ylabel="Rate (Hz)")
axes[1].grid(alpha=.18)
axes[2].imshow(CARPET_RGB)
axes[2].set(title="Photographic RGB sample\\nambientCG Carpet015 · CC0")
axes[2].axis("off")
plt.show()

# The rate decoder is a representation check, not evidence of calibration learning.
assert np.allclose([speed_decode(speed_encode(float(s))) for s in v], v)
if not experiment_config["recallRange"]:
    assert not np.any(recall["referenceAvailable"]), "Recall should not receive LiDAR when disabled."
    assert np.allclose(recall["gainCarpet"], recall["gainCarpet"][0]), "No reference: gain must stay frozen."
""")

md(r"""
## 7. Interface reserved for the associative method

The environment, sensor packets, random seeds, reset fixture, and scoring rules are
already specified. A later method should receive the same causal observations as
the baseline: wheel speed, a photographic camera patch or its fixed features, and
an optional range measurement, with timestamps and units. It should return its
predicted speed, optional state estimate, and explicitly defined persistent memory.

The browser model's estimator factory and the Python `SurfaceEKF` boundary separate
estimation from the world. Replace or wrap that estimator when the associative
mechanism has been chosen. Ground-truth surface gains, chassis coordinates, and
evaluation errors are not permitted inputs. Do not add a curve called “associative
learning” until an actual method supplies those predictions.

This setup leaves the learning rule, neural memory representation, plasticity
mechanism, and training requirements undecided. The current Bayesian baseline
already has memory; a future comparison must not remove that capability to create
an artificially weak control.

## 8. Record and interpret a run

For a report, record the seed, gain and noise settings, reference availability,
initial and final gain posteriors, and signed endpoint and trajectory errors.
Use multiple seeds before drawing a statistical conclusion.

1. Explain why wheel speed can remain high while ground speed decreases on carpet.
2. Compare the first and later traversal with the reference removed during recall.
   What changes when the same baseline starts recall with its memory reset?
3. Set the carpet gain to 1. What improvement should remain possible, and what
   improvement should disappear?
4. Increase observation noise. Inspect both error and posterior uncertainty rather
   than assuming every individual seed improves.
5. Distinguish a remembered gain, a position correction, and the speed-cell rate
   representation. Which component currently performs each operation?

The synthetic slip law is intentionally small and stationary. It does not model
wheel torque, deformable carpet mechanics, arbitrary illumination, a general visual
classifier, camera extrinsics, or changing slip dynamics. The rate-code readout
does not establish a biological mechanism for calibration. These limits define the
baseline environment to which a new learning method can be added.

## References

(surface-lab-ref-1)=
[1] E. Kropff, J. E. Carmichael, M.-B. Moser, and E. I. Moser, “Speed cells in the medial entorhinal cortex,” *Nature*, vol. 523, pp. 419–424, 2015, doi: [10.1038/nature14622](https://www.nature.com/articles/nature14622).

(surface-lab-ref-2)=
[2] R. E. Kalman, “A new approach to linear filtering and prediction problems,” *J. Basic Eng.*, vol. 82, no. 1, pp. 35–45, 1960, doi: [10.1115/1.3662552](https://cs-www.cs.yale.edu/homes/yry/readings/general/Kalman1960.pdf).

(surface-lab-ref-3)=
[3] N. Roy and S. Thrun, “Online self-calibration for mobile robots,” in *Proc. IEEE Int. Conf. Robot. Autom. (ICRA)*, vol. 3, pp. 2292–2297, 1999. [Online]. Available: https://robots.stanford.edu/papers/roy_icra_calib.pdf.

(surface-lab-ref-4)=
[4] ambientCG, “Carpet 015,” photographic surface texture, CC0 1.0 Universal, 2022. [Online]. Available: https://ambientcg.com/view?id=Carpet015.
""")

nb = nbf.v4.new_notebook(cells=cells)
nb.metadata = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.12"},
}
target = ROOT / "notebooks" / "surface_calibration.ipynb"
nbf.write(nb, target)
print(f"Wrote {target.relative_to(ROOT)} with {len(cells)} cells.")
