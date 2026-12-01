"""Lab 11: a sensor-only, surface-conditioned speed-calibration experiment.

Runtime dependencies: NumPy and the Python standard library only.  The embedded
32 x 32 carpet RGB sample is from ambientCG Carpet015 (CC0, photogrammetry), the
same sample used by the browser lab.  No network or external image is required.

The Bayesian baseline learns two persistent *mean* gains from wheel odometry and
an independent end-wall range sensor.  Noise variances are assumed, not learned.
The fixed RGB classifier and deterministic speed-rate population are teaching
models; neither implements associative learning or a learned biological circuit.

The JS and Python engines use identical equations, camera sampling and defaults,
but independent RNG implementations. Fixed sensor replays and noiseless runs are
comparable; equal seed numbers do not promise equal noisy trajectories.
"""

import base64
import copy
import math
import zlib

import numpy as np


DEFAULTS = {
    "seed": 7, "dt": 0.05, "corridorLength": 12, "corridorWidth": 2,
    "startX": 1, "endX": 11, "carpetStart": 4, "carpetEnd": 7,
    "floorGain": 1, "carpetGain": 0.70, "wheelSpeed": 0.60,
    "odoSigma": 0.025, "slipSigma": 0.02, "lidarSigma": 0.04,
    "lidarHz": 4, "initialGainSD": 0.20, "fixtureSigma": 0,
    "recallRange": False, "cameraFootprint": 0.20,
    "contextThreshold": 0.80, "stableFrames": 3,
    "unknownGainSD": 0.40, "maxDuration": 60,
}

_CARPET_RGB_B64 = "mFlDnV5IoF5Gn11FnltDol5Eol5FoVxDoWBIoF9GoV5FoV9Hnl5HnltDmlpEn15HnlxEnltDnlxFoV9HoVxDoVxCn1tCmVlDn11EoV5GnV1Fml9JmltFl1lEmmBKmlxFmFpFm11GmlxGmFpFmlxGmVlEl1lEmFlEl1pFmFpEl1hDmVpFn19HoV9HnFpDmlxGnlxFomBIoF5HmVtGnFxFoV9Gnl1Fml1HmFlEmFpEmllDnVpDnVpDnFtEnlxFnFpDmVlCn11GnFtEmVlDnFtEmlpDmVlDmVpEmlpEmltFmlhBmFlDn15GnmBJm1xGn11FoV5Fo11EpWFHoF1EomBIoGBInV5Gnl5Hm1tEmFhCol5FnFhAn1tCn1xEnFpDnltDnltDn1pCnlpBnllAnVpBnlk/n1k/nlpBnltCnltCnVlAn1k/nlpBn1pBn1xEn1pCnVtDnV9Jm15Jm2BKm1tEn1pCn2BKomBHoFtCn1lAm11Hml9Jm1tEmVpEnF5HnVtDnF1HoV5HoF9GnVpDnl5HomBHnFhCm1hBmVpFn15HoF1FnVpDnl9IoF5GnV1Gn15Gm1tEnFtFmVpFnF1HmltEn15HmFlEmVtFm1xGm1xGm1lDnFpDnVtDnlxFnFxFnVtDmFdAl1lDmVpEl1hCmVlDnVtDmVhBl1hCl1lDmFpFmFdAlllDnFtEmlpDmVlDnVtDnFhAnFlBm1pDmVtFmllCnFpCm1tEmlpDmVlCllhCn1xEnVlBm1c/nFpDnF1GmFlDn11EoV1EoV9GoV5Fn11FoVxDoFtBoFpAoVxDn1xEnlxEoVxDoFxEoF1Fn15FoFxDnltEnmBInlxFoF1EnltCoVxDoFxDoF5FoFxEn1pBnF5InmBJnl1FnF1HnFxFnVpDmlpEm1xFmltFmltFomBIo2BHoWBIoF9HmllEnF1Gm1pEm1tFnF1GnFtEoWBIo2BHm1lBmlc/n11EnFxGnl5GomFInl1GnV1GnFtEm1tFmllCmllCm1tFm1pDm1xFm1tEmVhBnFpDmVpDlldCnlxEmVhCmltEnl9HmlxGmVtFmFdBllpFmlpEmFpDmVtFm1tEnF1Gn15GnVxElllEmlpDnFtEmVxGm1tEmFlDlldCnltCn11En1pBnVpCn11FnFc/mFdAoFxDoV1DoVtAoVxDoVtBoFtBn15Go19Hnl1FnlxFol9GoV1EolxCnFxFn11GnVtDn1xFoV5FolxCoVxCol1DoF1EoV1DolxCoVpAnF1HnV5HnFtDmFhCnl9ImllCn1xEoF9HoF9Gm1hAn15GoF5FmFdBnV1GmltFm11HmVlDmlpEoWFKoV9HnlxFnV5Gnl5Hm11HoGBJoV1En11Enl1Fo2BHo2FInlxDm1lCmllDmFhCmlpEm1tFmltFm1tEmFhBoF9HmltFllhCm1pEl1hCmFlDnFtFl1lEmVpEmFdBl1lDnl5Gm1xFmVpEm1tEnF5HnFtFnl1GnV9ImllCmlpDmFpFm1xFmVpEl1hDoF1EoF1En1tCn1xEoF9HnVpCmlpDn15HoVxDoFpAoVxCoVtBn1pBnFlCnllAnVpCn1xEoVtBnlxEoV5Fnl1GoFxEmFhCmltFoF5Go19FoV1EolxComBHol5FoV1EoV1DnV1HnFxGmlpDmltEnVxFm1tFm1lDm1lDnl5Hn11FoF5GoF9ImlhBnltCnV5HmVxHl1hCllhDml1HmFlDm1xGoF9InVxFnFxFm11GmFpFm1xGoWFJnl5Hnl9JoV9Hn1xEm1lDmlhCmllDnFpDm1tEmllDl1ZAnl5Gn11Fn11Fnl1FoF9Gn2BImltFm1xGmVtFmllCm15Im1tEnFxFl1lEn11GmlhBnVxGnVtEmlxFnVpCn15Gm1xFnl5Hm1tFnFtEnVtEnl5HoF1FnVxFnmBJnFhAmllCnVxFnl1FoF1EoV5Gn1xFnFtEomFIol9Gnl1Fnl1FoV5FoV1EoV1DnVtEnlxEnltDnFxGoF1FoFxDnllAnlpCnVtEnF1GoF1EoF1EnV1GnVxFnFtEnFxFnl1Gm1pDm1pDmlxGmFtFmFlEoF9IoV1Fol1EoF1FmFhCml1Il1hDllhDnl5Hm1tFmltEmltGnmBJn11GomFJoFxEnlxFnVxFnV5Hml1Hl1hDl1lEm1lCnFlBnVlCnVpDm1tEm1pDnl1EoF5Gnl1Fm1pCnlxFm1tFm1pDm1pEnVxEm1pCm1hAnVtDn11Fnl1EnFxFoV5GmFtFmFtFnl1GnV9InV1HnVxFnV5HoF5HnlxEnFpCnV5HnV5GnFtDn19In19Hn19HoVxDnlxEnlxDnFpCnV5HoF5GnVtDnF5Hm1tFm1xFnl5HoF1Fnl1FnltCoWBGoVtCmVhBmlpDnV1Gn15Gn15Ho2BHomJJnltDoFxDm1lCmFdBnFlBoVxDnVxFnFtEo19Gm1lCm11GmFpEmFlEm1hBm1hBmlpDmVpEmFlEml1HnlxEoFxDoWBHmVpEnlxEoF9Hm1xFmltFmltFmFpEnVxFomFIoF9HoWFJoV9GoV1DoV9Gnl5ImVhCm1tEoV5GoF5FnV9IoV1Fn1xEnVpBn1xFnVtEnl1Gm1tEmVlDmVxHm1lCnl1GnltEn11EnF5InVtEm1tEnFxGoV5FnVxEnVtDm1lCmFlDnF1Hm1pEn11FoFxDn15Gnl1FnV1GnF5InFxFoGFIolxCol1DnVlAnl9Inl5InVxGnFtEnWBKmltEnF1Gnl1FoFxEoV1Dol9FoVxCl1dBm1tEoF1EoFxDoFtCol1DnVtDm1xGnFxFnVxFn1pCn11Fn11FomBHp2RKoV9GnltDoGBJmVpFl1dCoWBHoFxDn1tDmltFnFxGnFxFm1pEmVlDnV5Hm11GnVxFomFInl1FnFxFnFtFmlpEm1xFmltEnl9HoWFJm1tEmVpDmltFnl1GoGBIn1xFoV1Fnl1FnFtEoF1Fn1xEnVlBnVxEnVxFnlxEnVpBmltEn1xFoFxEnVpCn1xEn1xEmFpFn15GnFxFnl1Gol5FnVtDn1tDoFxEmVpEnl9Jn1tDnVlBnVlCn11Fn11Gnl5Hm1pEmlpDn1xEoF1FnFtEnFtEnFxFnVxFnVtEnFpDn19HmlhAnV1Fm1tEnFxFnFxEmlpDm1tEm1pDnFtDnV1FnFxFm1lCmVlCmVlDmltFnF1Gnl5Hn1xEpWFIo2BIoGBIn15Gn19In1xDnF1Hm1xGmlpDmVpEmVlCmlpDnVxFn19Inl1GnFpDl1dCnl5HmVlCnVtEnl1GnlxFnl1Fn11Fn11FnlxEnl1GoF5Gn19HmVhCmFhCn15HoFtDoV9GoF9HoV9HoF5Fm1pDnV9IoV5GnVxFnVtEnVpCn1xEn15GoF9Gn15Hn15Gn1xDn1xDnFxFnVxFn15GoFtCn19HoF9GoWFJnl5Hn1xEn2FJnl5GnlxEnV1GoF9IoF5HnF1GnVtFm1tFm1pDomFIoV1EoF1EoGBIoV1En11FnllBol5Fo2FHo2BGoVxDoGBIoV1Enl5GomJJo2FImFdBmlxFnV1Go19GoF1EoWBIoVxDoWBHn1tDn1xEoFxDoV1Go15FoF5Gn15FnlxDnl1Gn19Inl1HnmBJnV5GnV9ImlpEmlxFoWJKnl1Gnl5Inl9InmBJnmBJn15Hnl1GnlxFnl5GoWFJnmBJnV9Inl9Inl9Inl9Jnl5IoF5GpGNKn15GnlpCoV9Hnl1FnV1FoGBIol9HoV1Fn19In1tDnlg/n1xDomJKoV5Go2FIoFxDoF1Eol1Eol1Do2JJoVxDnVxEnlxEoV1EomFJoV5FpGFIo2BHoV9HnVtEoF5FmlpEnVtEnl1GoGBJomJKnl9HnltDnlpCnVtEnlpDoF1FoF1Fm1dAnVpDnltDn1tDnVhBnFlCoF5GoF5GnltDnFhAn1xEoGBHoV5GnVtDnFhBnFpDn1xEnFhBnFpCnVtDoFxEoF1FpGBHnVxFnVtEnVpDn1xFoF5Gnl1Fo19HoF9Hn2BJnF1GnF1GnWBJnWBJml1HoF5HpGFInV5Im1lCoF5GnVpDnVxEoWBHoWBIoWBIomFJoF5FomBHnl1Fo19GoV9Go15EpF5Eol5GoF5Gol9H"
CARPET_RGB = np.frombuffer(base64.b64decode(_CARPET_RGB_B64), dtype=np.uint8).reshape(32, 32, 3).copy()
FLOOR_RGB = np.broadcast_to(np.array([223, 226, 229], dtype=np.uint8), (32, 32, 3)).copy()
TEXTURE_PROVENANCE = {
    "asset": "Carpet015", "sourcePage": "https://ambientcg.com/view?id=Carpet015",
    "license": "CC0-1.0", "technique": "Surface Photogrammetry",
    "cameraSampleSha256": "4332ddd9e338c007b812283b701c0c185e506f6b2258250237ea101b2115ee35",
    "sampleMethod": "BOX downsample of the original 1024 x 1024 color map to 32 x 32 RGB",
    "floorSource": "Synthetic uniform RGB(223,226,229)",
}
SPEED_SLOPES = 22.0 + 4.0 * np.arange(12)
SPEED_BASELINES = 2.0 + 0.25 * np.arange(12)


def configuration(config=None):
    """Normalize the same controls as the browser engine (all distances in m)."""
    supplied = dict(config or {})
    if "recallReference" in supplied and "recallRange" not in supplied:
        supplied["recallRange"] = supplied["recallReference"]
    c = dict(DEFAULTS, **supplied)
    for key, default in DEFAULTS.items():
        if isinstance(default, bool):
            continue
        try:
            value = float(c[key])
        except (TypeError, ValueError):
            value = float(default)
        c[key] = value if math.isfinite(value) else float(default)
    c["seed"] = int(c["seed"]) & 0xFFFFFFFF
    for key, low, high in [
        ("dt", .005, .1), ("floorGain", .2, 1.5), ("carpetGain", .2, 1.5),
        ("wheelSpeed", .1, 1), ("initialGainSD", .001, 1),
        ("cameraFootprint", .02, 1), ("maxDuration", 5, 180),
    ]:
        c[key] = min(high, max(low, c[key]))
    for key in ("odoSigma", "slipSigma", "lidarSigma", "fixtureSigma"):
        c[key] = max(0, c[key])
    c["lidarHz"] = min(1 / c["dt"], max(.1, c["lidarHz"]))
    c["stableFrames"] = max(1, int(math.floor(c["stableFrames"] + .5)))
    c["recallRange"] = bool(c["recallRange"])
    if not (0 < c["startX"] < c["carpetStart"] < c["carpetEnd"]
            < c["endX"] < c["corridorLength"]):
        raise ValueError("Invalid corridor geometry")
    return c


def _rgb_array(texture, label="texture"):
    if isinstance(texture, dict):
        width, height = int(texture["width"]), int(texture["height"])
        channels = int(texture.get("channels", 3))
        a = np.asarray(texture["data"]).reshape(height, width, channels)
    else:
        a = np.asarray(texture)
    if a.ndim != 3 or a.shape[2] not in (3, 4) or min(a.shape[:2]) < 1:
        raise ValueError(f"{label} must be an H x W x 3 (or 4) RGB array")
    if not np.all(np.isfinite(a)) or np.any(a < 0) or np.any(a > 255):
        raise ValueError(f"{label} RGB values must be finite and in [0,255]")
    return np.asarray(a[..., :3], dtype=np.uint8)


def sample_camera(x, config=None, texture=None, size=8, tile_metres=.40):
    """SIMULATOR sensor generator: world x is used only to render RGB pixels.

    The returned contact-centred patch contains no hidden surface ID or gain.
    Camera sampling is performed at the start of each motion interval.
    """
    c = configuration(config)
    carpet = _rgb_array(CARPET_RGB if texture is None else texture)
    frame = np.empty((size, size, 3), dtype=np.uint8)
    for py in range(size):
        for px in range(size):
            wx = x + ((px + .5) / size - .5) * c["cameraFootprint"]
            wy = ((py + .5) / size - .5) * c["cameraFootprint"]
            rgb = carpet if c["carpetStart"] <= wx < c["carpetEnd"] else FLOOR_RGB
            height, width = rgb.shape[:2]
            ix = math.floor(wx / tile_metres * width) % width
            iy = math.floor(wy / tile_metres * height) % height
            frame[py, px] = rgb[iy, ix]
    return frame


def extract_appearance(frame):
    """Fixed, explicitly engineered RGB/texture thresholds; no learned labels."""
    a = _rgb_array(frame, "camera frame").astype(float) / 255.0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    red_fraction = float(np.mean((r > 1.28 * g) & (r > 1.35 * b) & (r - g > .10)))
    means = np.mean(a, axis=(0, 1))
    red_excess = float(means[0] - (means[1] + means[2]) / 2)
    lum = .2126 * r + .7152 * g + .0722 * b
    edge_sum = float(np.abs(np.diff(lum, axis=0)).sum() + np.abs(np.diff(lum, axis=1)).sum())
    edge_count = (a.shape[0] - 1) * a.shape[1] + (a.shape[1] - 1) * a.shape[0]
    edge = edge_sum / max(1, edge_count)
    saturation = float(np.max(means) - np.min(means))
    context, confidence = "unknown", 0.0
    if red_fraction >= .875 and red_excess > .15 and edge > .0003:
        context, confidence = "carpet", red_fraction
    elif red_fraction <= .125 and saturation < .10 and .08 < float(lum.mean()) < .97:
        context, confidence = "floor", 1 - red_fraction
    return {"context": context, "confidence": confidence, "features": {
        "meanRGB": means.tolist(), "redFraction": red_fraction, "redExcess": red_excess,
        "luminanceStd": float(lum.std()), "textureEdge": edge, "saturation": saturation,
    }}


def speed_encode(speed):
    """Twelve deterministic firing rates in Hz: r_i=b_i+k_i max(0,v)."""
    v = np.asarray(speed, dtype=float)
    if not np.all(np.isfinite(v)):
        raise ValueError("Speed must be finite, in m/s")
    return SPEED_BASELINES + np.maximum(0.0, v)[..., None] * SPEED_SLOPES


def speed_decode(rates):
    """Decode nonnegative speed from the rate population, not from position."""
    r = np.asarray(rates, dtype=float)
    if r.ndim < 1 or r.shape[-1] != 12 or not np.all(np.isfinite(r)) or np.any(r < 0):
        raise ValueError("Twelve nonnegative finite rates in Hz are required")
    decoded = np.maximum(0.0, np.sum(SPEED_SLOPES * (r - SPEED_BASELINES), axis=-1)
                         / np.sum(SPEED_SLOPES ** 2))
    return float(decoded) if decoded.ndim == 0 else decoded


def fresh_memory(config=None):
    c = configuration(config)
    return {"gains": [1.0, 1.0], "covariance": [[c["initialGainSD"] ** 2, 0.0],
                                               [0.0, c["initialGainSD"] ** 2]]}


def _checked_memory(memory, c):
    m = fresh_memory(c) if memory is None else memory
    gains = np.asarray(m["gains"], dtype=float)
    p = np.asarray(m["covariance"], dtype=float)
    if gains.shape != (2,) or not np.all(np.isfinite(gains)) or np.any(gains <= 0) or np.any(gains > 3):
        raise ValueError("Memory requires two positive finite gains")
    if p.shape != (2, 2) or not np.all(np.isfinite(p)):
        raise ValueError("Memory requires a 2 x 2 gain covariance")
    if (np.any(np.diag(p) < 0) or abs(p[0, 1] - p[1, 0]) > 1e-8
            or np.linalg.det(p) < -1e-10):
        raise ValueError("Memory covariance must be symmetric positive semidefinite")
    return {"gains": gains.tolist(), "covariance": p.tolist()}


class SurfaceEKF:
    """Augmented filter [distance from known start, floor gain, carpet gain].

    Only step's dt, u, range and appearance context/confidence are consumed.
    Ground-truth fields, if supplied accidentally, are ignored.  g multiplies
    raw wheel velocity. It is not a motor command or a ground-speed observation.

    The prediction is linear in the augmented state conditional on measured u;
    the input-noise variance uses the current gain (an EKF approximation).
    """

    def __init__(self, config=None, memory=None):
        self.config = configuration(config)
        self.R = self.config["lidarSigma"] ** 2
        self.state = None
        self.reset_pose(memory)

    def reset_pose(self, memory=None):
        """Place at the known independent start fixture; retain gain memory.

        Clearing x-g covariance is justified here by discarding the old pose.
        This method also resets the per-traversal speed-cell distance integral.
        """
        if memory is None and self.state is not None:
            memory = self.export_memory()
        m = _checked_memory(memory, self.config)
        self.state = np.array([0.0, *m["gains"]], dtype=float)
        self.P = np.zeros((3, 3))
        self.P[0, 0] = self.config["fixtureSigma"] ** 2
        self.P[1:, 1:] = np.asarray(m["covariance"])
        self.speed_distance = 0.0
        self.last_context = "unknown"
        self.stable = 0
        self.pure_span = False
        self.unknown_distance = 0.0
        return self.snapshot()

    def export_memory(self):
        return {"gains": self.state[1:].tolist(), "covariance": self.P[1:, 1:].tolist()}

    def snapshot(self, **extra):
        result = {
            "distance": float(self.state[0]), "gains": self.state[1:].tolist(),
            "gainSD": np.sqrt(np.maximum(0, np.diag(self.P)[1:])).tolist(),
            "positionSD": float(np.sqrt(max(0, self.P[0, 0]))),
            "covariance": self.P.tolist(), "speedDistance": self.speed_distance,
            "context": self.last_context, "stableFrames": self.stable,
            "calibrationSpanPure": self.pure_span,
        }
        result.update(extra)
        return result

    def _joseph(self, gain, residual):
        self.state += gain * residual
        a = np.eye(3)
        a[:, 0] -= gain
        self.P = a @ self.P @ a.T + np.outer(gain, gain) * self.R
        self.P = (self.P + self.P.T) / 2
        np.fill_diagonal(self.P, np.maximum(0, np.diag(self.P)))

    def step(self, packet):
        dt, u = float(packet["dt"]), float(packet["u"])
        if not math.isfinite(dt) or dt <= 0 or not math.isfinite(u):
            raise ValueError("Packet requires finite positive dt and finite encoder velocity")
        appearance = packet.get("appearance") or {}
        context = appearance.get("context", "unknown")
        try:
            confidence = float(appearance.get("confidence", 0))
        except (TypeError, ValueError):
            confidence = 0.0
        if context not in ("floor", "carpet") or not confidence >= self.config["contextThreshold"]:
            context = "unknown"
        if context == "unknown" or context != self.last_context:
            self.pure_span = False
            self.stable = 0 if context == "unknown" else 1
        else:
            self.stable += 1
        self.last_context = context
        gain_index = {"floor": 1, "carpet": 2}.get(context, -1)
        predictive_gain = 1.0 if gain_index < 0 else float(self.state[gain_index])
        predictive_speed = predictive_gain * u
        rates = speed_encode(predictive_speed)
        decoded_speed = speed_decode(rates)
        # This integral is calculated BEFORE this step's range update and is
        # never changed by a later posterior pose correction or range anchor.
        self.speed_distance += decoded_speed * dt
        self.state[0] += predictive_speed * dt
        f = np.eye(3)
        if gain_index > 0:
            f[0, gain_index] = u * dt
        self.P = f @ self.P @ f.T
        c = self.config
        self.P[0, 0] += (predictive_gain ** 2 * c["odoSigma"] ** 2 + c["slipSigma"] ** 2) * dt ** 2
        if gain_index < 0:
            next_distance = self.unknown_distance + abs(u) * dt
            self.P[0, 0] += c["unknownGainSD"] ** 2 * (next_distance ** 2 - self.unknown_distance ** 2)
            self.unknown_distance = next_distance
        else:
            self.unknown_distance = 0.0
        update, innovation, gain_updated = "prediction", None, False
        measured_range = packet.get("range")
        range_valid = (isinstance(measured_range, (int, float, np.number))
                       and math.isfinite(float(measured_range))
                       and 0 <= measured_range <= c["corridorLength"])
        if range_valid:
            observation = c["corridorLength"] - c["startX"] - float(measured_range)
            innovation = float(observation - self.state[0])
            if not self.pure_span and gain_index > 0 and self.stable >= c["stableFrames"]:
                # Explicitly replace pose with a new independent measurement.
                # Merely deleting cross-covariances at a boundary is not valid.
                self.state[0] = observation
                self.P[0, 0] = self.R
                self.P[0, 1:] = 0
                self.P[1:, 0] = 0
                self.pure_span = True
                update = "reference-anchor"
            else:
                s = self.P[0, 0] + self.R
                if s > 1e-18:
                    gain = self.P[:, 0].copy() / s
                    if not self.pure_span:
                        gain[1:] = 0
                    proposed = self.state[1:] + gain[1:] * innovation
                    if np.any(proposed <= .2) or np.any(proposed >= 1.8):
                        gain[1:] = 0
                        update = "gain-quality-gate"
                    else:
                        update = "joint-update" if self.pure_span else "position-only"
                    gain_updated = bool(np.abs(gain[1:]).sum() > 0)
                    self._joseph(gain, innovation)
                else:
                    update = "zero-variance-consistent"
        return self.snapshot(predictiveGain=predictive_gain, predictiveSpeed=predictive_speed,
                             decodedSpeed=decoded_speed, rates=rates.tolist(), update=update,
                             innovation=innovation, gainUpdated=gain_updated)


def commanded_wheel_speed(t, config=None):
    c = configuration(config)
    multipliers = (.75, 1.0, .85, 1.10)
    return c["wheelSpeed"] * multipliers[math.floor(t / 4) % 4]


def _rng(seed, channel):
    # Stable channel hashing and separate NumPy streams: disabling LiDAR cannot
    # change wheel or physical-slip samples. Not the browser's RNG algorithm.
    return np.random.default_rng(np.random.SeedSequence([int(seed), zlib.crc32(channel.encode("utf-8"))]))


def _summary_metrics(trace, endpoint_guard):
    truth = trace["trueDistance"]
    def errors(name):
        e = trace[name] - truth
        return {"distanceRMSE": float(np.sqrt(np.mean(e ** 2))), "finalDistanceError": float(e[-1])}
    retained, reset = errors("ekfDistance"), errors("resetEkfDistance")
    for target, name, speed in ((retained, "cellDistance", "decodedSpeed"),
                                (reset, "resetCellDistance", "resetDecodedSpeed")):
        e = trace[name] - truth
        target.update(speedDistanceRMSE=float(np.sqrt(np.mean(e ** 2))),
                      finalSpeedDistanceError=float(e[-1]),
                      speedRMSE=float(np.sqrt(np.mean((trace[speed] - trace["trueSpeed"]) ** 2))))
    return {"retained": retained, "reset": reset, "raw": errors("rawDistance"),
            "duration": float(trace["t"][-1]), "endpointGuard": int(endpoint_guard),
            "reachedEnd": bool(endpoint_guard), "referencesDelivered": int(trace["referenceAvailable"].sum()),
            "gainUpdates": int(trace["gainUpdated"].sum()),
            "contextUnknownFraction": float(np.mean(trace["context"] == "unknown"))}


def run_experiment(config=None, texture=None, initial_memory=None):
    """Run one learning pass and one matched remembered/reset recall pass.

    Returns {config, trials:{learning,recall}, memory, posterior, metrics, metadata}.
    Trial traces are dicts of NumPy arrays, plus startMemory/endMemory/resetMemory,
    metrics and sensorPackets.  All methods in a pass receive identical packets.
    By default recall delivers no range measurements, isolating saved calibration.
    """
    c = configuration(config)
    carpet = _rgb_array(CARPET_RGB if texture is None else texture)
    initial = _checked_memory(initial_memory, c)

    def run_pass(name, memory, use_range):
        retained, reset = SurfaceEKF(c, memory), SurfaceEKF(c)
        slip_rng, odo_rng, range_rng = [_rng(c["seed"], name + suffix)
                                       for suffix in ("/physics", "/encoder", "/range")]
        rows, packets = [], []
        x, raw_distance, endpoint_guard = c["startX"], 0.0, 0
        stride = max(1, int(math.floor(1 / (c["lidarHz"] * c["dt"]) + .5)))
        for i in range(math.ceil(c["maxDuration"] / c["dt"])):
            t0, t, old_x = i * c["dt"], (i + 1) * c["dt"], x
            wheel = commanded_wheel_speed(t0, c)
            # World truth is used ONLY to generate the actual motion and sensors.
            true_surface = "carpet" if c["carpetStart"] <= x < c["carpetEnd"] else "floor"
            true_gain = c["carpetGain"] if true_surface == "carpet" else c["floorGain"]
            physical_speed = max(0.0, true_gain * wheel + c["slipSigma"] * slip_rng.normal())
            candidate_x = x + physical_speed * c["dt"]
            endpoint_intervention = candidate_x >= c["endX"]
            endpoint_overshoot = max(0.0, candidate_x - c["endX"])
            x = min(c["endX"], candidate_x)
            if endpoint_intervention:
                endpoint_guard += 1
            true_speed = (x - old_x) / c["dt"]
            u = wheel + c["odoSigma"] * odo_rng.normal()
            range_noise = range_rng.normal()  # draw even if that sensor is disabled
            reference_sample = (i + 1) % stride == 0
            generated_range = c["corridorLength"] - x + c["lidarSigma"] * range_noise if reference_sample else None
            measured_range = generated_range if use_range and not endpoint_intervention else None
            camera = sample_camera(old_x, c, carpet)
            appearance = extract_appearance(camera)
            packet = {"dt": c["dt"], "u": float(u), "range": measured_range, "appearance": appearance}
            a, b = retained.step(packet), reset.step(packet)
            raw_distance += u * c["dt"]
            # Scoring truth is attached AFTER the estimator calls, never supplied
            # to the filter, rate encoder, calibration gate or memory retrieval.
            rows.append({
                "t": t, "trueX": x, "trueDistance": x - c["startX"], "trueSpeed": true_speed,
                "wheelSpeed": wheel, "odoSpeed": u, "predictiveSpeed": a["predictiveSpeed"],
                "decodedSpeed": a["decodedSpeed"], "resetDecodedSpeed": b["decodedSpeed"],
                "rawDistance": raw_distance, "cellDistance": a["speedDistance"],
                "resetCellDistance": b["speedDistance"], "ekfDistance": a["distance"],
                "resetEkfDistance": b["distance"], "gainFloor": a["gains"][0],
                "gainCarpet": a["gains"][1], "sdFloor": a["gainSD"][0], "sdCarpet": a["gainSD"][1],
                "context": a["context"], "confidence": appearance["confidence"],
                "referenceAvailable": measured_range is not None,
                "range": np.nan if measured_range is None else measured_range,
                "speedRates": a["rates"], "cameraFrames": camera,
                "gainUpdated": a["gainUpdated"], "update": a["update"],
                "positionSD": a["positionSD"], "covariance": a["covariance"],
                "trueSurface": true_surface, "trueGain": true_gain,
                "endpointIntervention": endpoint_intervention, "endpointOvershoot": endpoint_overshoot,
            })
            packets.append(copy.deepcopy(packet))
            if endpoint_intervention:
                break
        trace = {key: np.asarray([row[key] for row in rows]) for key in rows[0]}
        trace["startMemory"] = copy.deepcopy(memory)
        trace["endMemory"] = retained.export_memory()
        trace["resetMemory"] = reset.export_memory()
        trace["sensorPackets"] = packets
        trace["metrics"] = _summary_metrics(trace, endpoint_guard)
        return trace

    learning = run_pass("learning", initial, True)
    learned = _checked_memory(learning["endMemory"], c)
    recall = run_pass("recall", learned, c["recallRange"])
    memory = {"initial": initial, "learned": learned, "final": copy.deepcopy(recall["endMemory"])}
    return {"config": c, "trials": {"learning": learning, "recall": recall}, "memory": memory,
            "posterior": memory["final"], "metrics": {"learning": learning["metrics"], "recall": recall["metrics"]},
            "metadata": {
                "estimator": "Augmented EKF [distance from known start, floor gain, carpet gain]",
                "noise": "Supplied known per-sample velocity/range SDs; no variance learning. Qxx=(g^2*odoSigma^2+slipSigma^2)*dt^2.",
                "rng": "Independent NumPy streams per pass and sensor, not bit-identical to browser JavaScript.",
                "speedCells": "Twelve deterministic nonnegative linear rate codes. No spikes or synaptic learning; negative odometry is rectified for speed only.",
                "causalSpeed": "Prior gain times measured wheel velocity is encoded before the current LiDAR correction; its integral receives no position snaps.",
                "memory": "Gain means and full 2x2 covariance persist across an independent known-start reset.",
                "camera": "Actual photo texels in an 8x8 contact-centred patch; fixed classifier, not learned visual association.",
                "reference": "Known straight corridor end wall with fixed +X heading; no longitudinal information would come from parallel side walls alone.",
                "scope": "One-way motion: position relative to start equals traveled distance. No collision-avoidance claim.",
                "endpoint": "Final physical fixture clamp is logged; its range is withheld from learning. Physical speed is nonnegative-clipped, which matters near zero.",
                "textureProvenance": copy.deepcopy(TEXTURE_PROVENANCE) if texture is None else {"providedRGB": True},
                "associativeLearning": "Reserved for a later lab; not implemented here.",
            }}


__all__ = ["DEFAULTS", "CARPET_RGB", "FLOOR_RGB", "TEXTURE_PROVENANCE", "SurfaceEKF",
           "configuration", "sample_camera", "extract_appearance", "speed_encode", "speed_decode",
           "fresh_memory", "commanded_wheel_speed", "run_experiment"]
