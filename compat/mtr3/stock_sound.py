"""Carry the authored BVE profiles and their event dependencies into NTE packs."""
# SPDX-License-Identifier: AGPL-3.0-only
import json
import re


def select_nte(head):
    # MTR 3.2.2 has one sound configuration for the whole train. The lead
    # engine drives that configuration even for rakes with unpowered coaches.
    sound = head.get("bveSoundBaseResource", "")
    if sound.startswith("ct_"):
        if not re.fullmatch("ct_[a-z0-9]+", sound):
            raise ValueError("Invalid sound profile " + sound)
        return sound
    # Retain backwards compatibility with MTR 4 packs predating these profiles.
    if sound in {"a_train", "london_underground_1995",
                 "london_underground_1996", "london_underground_d78"}:
        return sound
    return "a_train"


def copy_sounds(z, put, trains):
    profiles = {v["bve_sound_base_id"] for v in trains.values()
                if v["bve_sound_base_id"].startswith("ct_")}
    if not profiles:
        return
    index = "assets/mtr/sounds.json"
    src = json.loads(z.read(index))
    used, files = {}, set()
    for profile in sorted(profiles):
        base = "assets/mtr/sounds/" + profile + "/"
        cfg = z.read(base + "sound.cfg")
        put(base + "sound.cfg", cfg)
        put(base + "train.dat", z.read(base + "train.dat"))
        for name in re.findall(rb"=\s*([a-z0-9]+)\.wav", cfg):
            event = profile + "_" + name.decode()
            used[event] = src[event]
            for clip in src[event]["sounds"]:
                ref = clip["name"]
                if not re.fullmatch("mtr:ct_[a-z0-9]+/[a-z0-9]+", ref):
                    raise ValueError(ref)
                files.add("assets/mtr/sounds/" + ref[4:] + ".ogg")
    for path in sorted(files):
        put(path, z.read(path))
    put(index, json.dumps(used, sort_keys=True, separators=(",", ":")).encode())
