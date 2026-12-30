"""Build original mechanical sound effects for MTR 4 and MTR 3 + NTE.

No samples or recordings. Each cross-platform BVE4 table mixes a driven
component with a second load-/speed-dependent component. Each named profile
models an acoustic family, not a claim to recreate a particular recording.
Run under Python 3 with numpy and an FFmpeg build with libvorbis.
"""
# SPDX-License-Identifier: AGPL-3.0-only
import json
import math
import subprocess
from dataclasses import dataclass
from functools import lru_cache

import numpy as np


@dataclass(frozen=True)
class Profile:
    surface: str
    traction: str
    base_hz: int
    knee: int       # speed at the change from launch to cruise, in km/h
    coast: float
    door: str
    fan: int        # auxiliary equipment resonance in Hz


PROFILES = {
    "hsr": Profile("fast", "inverter", 172, 78, .21, "plug", 74),
    "emu": Profile("fast", "inverter", 140, 59, .24, "plug", 86),
    "rapid": Profile("rail", "inverter", 188, 49, .26, "slide", 96),
    "loco": Profile("heavy", "inverter", 112, 52, .30, "plug", 52),
    "dc": Profile("heavy", "brush", 90, 54, .31, "fold", 50),
    "diesel": Profile("heavy", "diesel", 96, 56, .33, "fold", 42),
    "coach": Profile("rail", "trailer", 127, 75, .92, "fold", 68),
    "freight": Profile("heavy", "trailer", 113, 65, .94, "", 0),
    "metroa": Profile("rail", "inverter", 159, 39, .20, "slide", 100),
    "metrob": Profile("rail", "inverter", 194, 34, .23, "slide", 106),
    "metrolinear": Profile("rail", "linear", 208, 39, .22, "slide", 103),
    "tram": Profile("street", "inverter", 219, 33, .19, "plug", 108),
    "vintage": Profile("street", "brush", 128, 23, .28, "fold", 0),
    "rubber": Profile("rubber", "inverter", 182, 42, .22, "slide", 90),
    "maglev": Profile("air", "linear", 162, 47, .28, "slide", 64),
    "transrapid": Profile("air", "linear", 106, 138, .35, "plug", 55),
}
WHEEL = {"heavy", "rail", "fast", "street"}


def family(v):
    group, key, *rest = v["id"].split("_")
    if group == "cn":
        if key.startswith("df"):
            return "diesel"
        if key.startswith("ss"):
            return "dc"
        if key.startswith("hxd"):
            return "loco"
        if key == "cr200j":
            return "loco" if rest[0] == "power" else "coach"
        if key.startswith(("cr400", "cr300", "crh380", "crh3", "tw700")):
            return "hsr"
        if key.startswith(("emu8", "emu9", "crh6")):
            return "rapid"
        if key.startswith(("crh", "temu", "emu")):
            return "emu"
        if "25" in key:
            return "coach"
        if key in {"c70", "p70", "x70", "nx70", "gq70"}:
            return "freight"
    if group == "cmetro":
        if key == "gz5":
            return "metrolinear"
        if key in {"gz18", "sz11", "bj19", "hz19", "cd18", "tyexp", "tyloc", "wzs1", "jh1"}:
            return "rapid"
        # Preserve the original catalogue's two principal metro families.
        return "metroa" if v.get("bveSoundBaseResource") in ("a_train", "ct_metroa") else "metrob"
    if group == "curban":
        if key == "smt":
            return "transrapid"
        if key in {"csm", "fhm", "bs1", "red"}:
            return "maglev"
        if key in {"cq2", "cq3", "cq2n", "wu1", "wu2", "whsky", "cdsky", "byd", "tpbr", "teda"}:
            return "rubber"
        if key in {"hkt", "hkt2", "dlold", "ccold"}:
            return "vintage"
        if key == "tpyel":
            return "metrob"
        return "tram"
    raise ValueError("Unassigned traction family " + v["id"])


RATE = 32000
TAU = math.tau


def render(kind, variant):
    # Every periodic component has an integer number of cycles in the loop.
    # Spectral shaping in a circular FFT avoids a noise discontinuity.
    seed = int.from_bytes((kind + "." + variant).encode(), "little")
    rng = np.random.default_rng(seed)
    t = np.arange(2 * RATE) / RATE
    hz = np.fft.rfftfreq(len(t), 1 / RATE)

    def band(centre, spread):
        shape = np.exp(-.5 * ((hz - centre) / spread) ** 2)
        shape *= np.minimum(1, hz / 42) ** 2
        y = np.fft.irfft(np.fft.rfft(rng.standard_normal(len(t))) * shape)
        return y / y.std()

    def tone(f, phase=0):
        return np.sin(TAU * round(2 * f) * .5 * t + phase)

    def impulse(at, decay):
        x = np.maximum(0, t - at)
        return (1 - np.exp(-2000 * x)) * np.exp(-x / decay)

    if kind == "run":
        # Wheel/rail noise, elastic tyres, or wind pressure only.
        f, rattle, air = {
            "heavy": (69, .49, .12), "rail": (94, .35, .25),
            "street": (120, .47, .19), "fast": (85, .14, .47),
            "rubber": (130, 0, .29), "air": (84, 0, .56),
        }[variant]
        y = .61 * band(f, 36) + .35 * band(285, 170) + air * band(910, 690)
        if rattle:
            y += rattle * band(1030, 260) * (.65 + .15 * tone(10.5) + .14 * tone(13))
        elif variant == "rubber":
            y += .37 * band(580, 126) * (.83 + .17 * tone(18))
        y *= 1 + .065 * tone(2.5) + .04 * tone(5)
        rms = .063 if variant != "air" else .051
    elif kind == "point":
        # A single wheelset response. The game handles bogie timing.
        f = {"street": 255, "rail": 191, "heavy": 134, "fast": 211}[variant]
        y = ((tone(f) + .37 * tone(2.37 * f)) * impulse(.009, .055)
             + band(1200, 860) * impulse(.009, .012)
             + .33 * band(550, 211) * impulse(.021, .046))
        y, rms = y[:int(.32 * RATE)], .015 if variant == "fast" else .039
    elif kind in {"open", "close"}:
        # Separate gasket, sliding and latch envelopes. No announcement or chime.
        closing = kind == "close"
        f = {"fold": 161, "slide": 319, "plug": 252}[variant]
        e = np.clip((t - .07) / .16, 0, 1) * np.clip((.92 - t) / .16, 0, 1)
        y = (.46 * band(360, 210) + .30 * band(1040, 430)) * e
        y += band(2230, 830) * impulse(.028 if not closing else .72, .15) * .78
        if variant != "fold":
            phase = f * t + (1 if closing else -1) * 23 * (t - .43) ** 2
            y += (.26 * np.sin(TAU * phase) + .07 * np.sin(TAU * phase * 3)) * e
        else:
            y += .48 * band(480, 103) * (impulse(.25, .22) + impulse(.57, .16))
        for at, gain in ((.02, .61 if closing else 1), (.86, 1.48 if closing else .75)):
            y += gain * (tone(118) + .65 * band(675, 408)) * impulse(at, .043)
            y += gain * .55 * band(2000, 660) * impulse(at + .04, .017)
        y, rms = y[:int(1.15 * RATE)], .068
    elif kind == "air":
        y = (band(2050, 760) + .25 * band(565, 243)) * impulse(.021, .20)
        y *= np.clip(1 - t, 0, 1)
        y, rms = y[:RATE], .046
    else:
        p = PROFILES[variant]
        f = p.base_hz
        if kind == "idle":
            if p.traction == "diesel":
                y = tone(p.fan) + .57 * tone(p.fan * 2) + .64 * band(89, 18)
                y += .46 * band(412, 250) * (.71 + .27 * tone(21))
                rms = .048
            else:
                y = .75 * band(p.fan, 16) + .45 * band(313, 165) + .18 * tone(p.fan)
                rms = .018
        elif kind == "drive":
            if p.traction == "trailer":
                y = band(f, 34) + .64 * band(813, 322)
            elif p.traction == "diesel":
                pulse = (1 + tone(f)) ** 2
                y = tone(f / 2) + .81 * tone(f) + .25 * tone(2 * f)
                y += .24 * pulse * band(340, 166) + .67 * band(74, 18)
            else:
                phase = .14 * tone(3.5) + .05 * tone(11)
                y = .48 * tone(f, phase) + .24 * tone(f * 2, phase) + .51 * band(f, 14)
                y += .27 * band(f * 2.7, 170)
                if p.traction == "brush":
                    y += .35 * band(4 * f, 70) * (.75 + .24 * tone(27))
                elif p.traction == "inverter":
                    y += .125 * tone(5 * f, 1.23 * tone(f / 2))
            rms = .057 if p.traction == "linear" else .082
        elif kind == "load":
            if p.traction == "trailer":
                y = band(352, 186) + .46 * band(1140, 682)
            elif p.traction == "diesel":
                y = band(245, 114) + .51 * band(1800, 704) + .13 * tone(1453)
            elif p.traction == "linear":
                y = band(593, 310) + .16 * tone(4 * f, tone(11.5)) + .5 * band(103, 60)
            elif p.traction == "brush":
                y = band(492, 120) + .34 * tone(3.5 * f) + .58 * band(1187, 530)
            else:
                y = band(650, 270) + .32 * tone(4.5 * f, 1.7 * tone(f / 3))
                y += .23 * tone(6 * f, .6 * tone(f / 2))
            rms = .051
        else:
            raise ValueError(kind)
    y -= y.mean()
    y *= min(.81 / np.max(np.abs(y)), rms / y.std())
    if kind in ("air", "point", "open", "close"):
        y[-192:] *= np.linspace(1, 0, 192)
    assert np.isfinite(y).all()
    return y.astype("<f4").tobytes()


@lru_cache(None)
def encode(kind, variant):
    # The bitexact muxer uses deterministic Ogg stream serial numbers.
    return subprocess.run([
        "ffmpeg", "-v", "error", "-nostdin", "-f", "f32le", "-ar", str(RATE),
        "-ac", "1", "-i", "pipe:0", "-flags:a", "+bitexact", "-fflags", "+bitexact",
        "-threads", "1", "-c:a", "libvorbis", "-q:a", "5", "-f", "ogg", "pipe:1",
    ], input=render(kind, variant), stdout=subprocess.PIPE, check=True).stdout


def train_table(p):
    # Both MTR BVE4 readers index all four tables at 0.2 km/h intervals.
    # Keep the quiet tail for high-speed use. Minecraft pitch spans .5 to 2.
    out = ["OPENBVE15311"]
    for phase in ("P1", "P2", "B1", "B2"):
        out.append("#MOTOR_" + phase)
        braking = phase.startswith("B")
        second = phase.endswith("2")
        for i in range(5 * 500 + 1):
            speed = i / 5
            v = speed / p.knee
            if p.traction == "diesel":
                pitch = .65 + .62 * math.tanh(2 * v)
                if braking:
                    pitch = .64 + .18 * math.tanh(v)
            elif p.traction == "trailer":
                pitch = .55 + .84 * math.tanh(v)
            else:
                pitch = .52 + 1.31 * math.tanh(.98 * v)
            if second:
                pitch = .82 + .60 * math.tanh(.54 * v)
                gain = .32 + .37 * math.tanh(1.7 * v)
            else:
                gain = .88 / (1 + .15 * max(0, v - 1))
            if braking and p.traction != "trailer":
                gain *= .25 if p.traction == "diesel" else (.75 if second else .66)
            gain *= min(1, speed / (6 if braking else 2.4))
            out.append(f"{int(second)},{100 * pitch:.1f},{round(128 * gain)}")
    return ("\n".join(out) + "\n").encode()


def apply(vehicles, read, write):
    """Patch car definitions and add BVE4 profiles, deduplicating audio clips."""
    profiles = set()
    for car in vehicles:
        key = family(car)
        profiles.add(key)
        car["bveSoundBaseResource"] = "ct_" + key
    events, written = {}, set()
    for key in sorted(profiles):
        profile = PROFILES[key]
        prefix = "ct_" + key
        folder = "assets/mtr/sounds/" + prefix + "/"
        lines = ["Version 1.0", "[MTR]", "MotorNoiseDataType = 4",
                 "DoorCloseSoundLength = 1", "BreakerDelay = 0",
                 f"MotorOutputAtCoast = {profile.coast}", "RegenerationLimit = 0"]

        def clip(slot, kind, variant, distance):
            if (kind, variant) not in written:
                write("assets/mtr/sounds/ct_" + variant + "/" + kind + ".ogg", encode(kind, variant))
                written.add((kind, variant))
            lines.append(f"{slot} = {kind}.wav")
            events[prefix + "_" + kind] = {"sounds": [{
                "name": f"mtr:ct_{variant}/{kind}", "attenuation_distance": distance
            }]}

        lines.append("[Run]")
        clip("0", "run", profile.surface, 28)
        lines.append("[Motor]")
        clip("0", "drive", key, 31)
        clip("1", "load", key, 26)
        if profile.surface in WHEEL:
            lines.append("[Joint]")
            clip("0", "point", profile.surface, 19)
            lines.append("[Brake]")
            clip("BcReleaseHigh", "air", "brake", 14)
        if profile.door:
            lines.append("[Door]")
            clip("Open", "open", profile.door, 14)
            clip("Close", "close", profile.door, 14)
        if profile.fan:
            lines.append("[Others]")
            clip("Noise", "idle", key, 14)
        write(folder + "sound.cfg", ("\n".join(lines) + "\n").encode())
        write(folder + "train.dat", train_table(profile))
    write("assets/mtr/sounds.json", json.dumps(events, sort_keys=True, separators=(",", ":")).encode())
