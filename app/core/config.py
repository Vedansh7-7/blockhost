"""Paths and settings. The local data folder comes from system.data_home()."""
import base64
import json
import os

from . import system

HOME = system.data_home()
SERVER_DIR = os.path.join(HOME, "server")
TMP_DIR = os.path.join(HOME, "tmp")
RECOVERED_DIR = os.path.join(HOME, "recovered")  # unsaved worlds moved aside; BlockHost never deletes these
GROUP_CACHE = os.path.join(HOME, "group.cache")
LEGACY_GROUP_CACHE = os.path.join(HOME, "group.dpapi")  # v1 name (Windows only)
SETTINGS = os.path.join(HOME, "settings.json")
SESSION = os.path.join(HOME, "session.json")   # crash-recovery marker
LOG_FILE = os.path.join(HOME, "launcher.log")

DEFAULT_SETTINGS = {"ram_gb": 3, "autosave_min": 20, "eula": False, "walkthrough_seen": False}

# Files that make up "the world" in an archive (everything else is re-creatable).
WORLD_ITEMS = ["world", "server.properties", "ops.json", "whitelist.json",
               "banned-players.json", "banned-ips.json", "usercache.json"]

HEARTBEAT_SEC = 60
STALE_SEC = 10 * 60
CLAIM_SETTLE_SEC = 6


def ensure_dirs():
    for d in (HOME, SERVER_DIR, TMP_DIR):
        os.makedirs(d, exist_ok=True)


# ---- several groups on one laptop ----
# groups.json lists every group this laptop has joined and which one is active. Each group keeps
# its own login cache, local world, temp files and unfinished-session marker in its own folder.
# The first group (from before v0.7) keeps the original top-level folder so its world never moves.
REGISTRY = os.path.join(HOME, "groups.json")
GROUPS_DIR = os.path.join(HOME, "groups")


def group_id(group) -> str:
    import hashlib
    return hashlib.sha1(group["state_id"].encode()).hexdigest()[:12]


def _dir_for(entry):
    return HOME if entry.get("legacy") else os.path.join(GROUPS_DIR, entry["id"])


def use_dir(d):
    """Point every per-group path at one group's folder."""
    global SERVER_DIR, TMP_DIR, SESSION, GROUP_CACHE
    SERVER_DIR = os.path.join(d, "server")
    TMP_DIR = os.path.join(d, "tmp")
    SESSION = os.path.join(d, "session.json")
    GROUP_CACHE = os.path.join(d, "group.cache")
    ensure_dirs()


def load_registry():
    reg = _read(REGISTRY, None)
    if reg is None:                                    # first run of v0.7: adopt the existing group
        reg = {"active": None, "groups": []}
        use_dir(HOME)
        old = cached_group()
        if old:
            gid = group_id(old)
            reg = {"active": gid, "groups": [{"id": gid, "name": old.get("group_name") or "My group", "legacy": True}]}
        _write(REGISTRY, reg)
    return reg


def list_groups():
    reg = load_registry()
    return [{"id": g["id"], "name": g["name"], "active": g["id"] == reg["active"]} for g in reg["groups"]]


def active_group():
    """Select the active group's folder and return its group record (or None)."""
    reg = load_registry()
    entry = next((g for g in reg["groups"] if g["id"] == reg["active"]), None)
    if not entry:
        use_dir(HOME)
        return None
    use_dir(_dir_for(entry))
    return cached_group()


def add_group(group):
    """Join (or re-join) a group and make it the active one."""
    reg = load_registry()
    gid = group_id(group)
    entry = next((g for g in reg["groups"] if g["id"] == gid), None)
    if entry is None:
        entry = {"id": gid, "name": group.get("group_name") or "Group", "legacy": False}
        reg["groups"].append(entry)
    entry["name"] = group.get("group_name") or entry["name"]
    reg["active"] = gid
    _write(REGISTRY, reg)
    use_dir(_dir_for(entry))
    cache_group(group)


def switch_group(gid):
    reg = load_registry()
    if not any(g["id"] == gid for g in reg["groups"]):
        raise ValueError("That group isn't on this laptop.")
    reg["active"] = gid
    _write(REGISTRY, reg)
    return active_group()


def remove_active_group():
    """Forget the active group's login on this laptop. Its local world files are left untouched."""
    reg = load_registry()
    forget_group()
    reg["groups"] = [g for g in reg["groups"] if g["id"] != reg["active"]]
    reg["active"] = reg["groups"][0]["id"] if reg["groups"] else None
    _write(REGISTRY, reg)
    return active_group()


def _read(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def _write(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, path)


def load_settings():
    return {**DEFAULT_SETTINGS, **_read(SETTINGS, {})}


def save_settings(s):
    _write(SETTINGS, s)


def load_session():
    return _read(SESSION, None)


def save_session(s):
    if s is None:
        try:
            os.remove(SESSION)
        except OSError:
            pass
    else:
        _write(SESSION, s)


# ---- group (shared secrets) ----

def cached_group():
    for path in (GROUP_CACHE, LEGACY_GROUP_CACHE):
        try:
            with open(path, "rb") as f:
                group = json.loads(system.unprotect_local(f.read()))
        except Exception:  # missing, from another user/machine, or damaged
            continue
        if path == LEGACY_GROUP_CACHE:
            cache_group(group)
            os.remove(LEGACY_GROUP_CACHE)
        return group
    return None


def cache_group(group):
    with open(GROUP_CACHE, "wb") as f:
        f.write(system.protect_local(json.dumps(group).encode()))


def forget_group():
    try:
        os.remove(GROUP_CACHE)
    except OSError:
        pass


def world_key(group) -> bytes:
    return base64.b64decode(group["world_key"])
