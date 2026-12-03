"""BlockHost logic tests. No Google account needed: Drive is replaced by an in-memory fake.

    python tests/test_logic.py           # crypto + lock / heartbeat / fencing / race
    python tests/test_logic.py --e2e     # also boots a real Minecraft server (needs Java + internet)
"""
import base64
import json
import os
import shutil
import sys
import tempfile
import threading
import time
import uuid
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "app"))
SCRATCH = tempfile.mkdtemp(prefix="bh_test_")
os.environ["BLOCKHOST_HOME"] = os.path.join(SCRATCH, "home")  # must be set before importing config

from core import config, crypto, mcserver, system, session as sess_mod  # noqa: E402

failures = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name, flush=True)
    if not cond:
        failures.append(name)


def expect(exc, fn, *a):
    try:
        fn(*a)
    except exc as e:
        return e
    return None


# ======================= crypto =======================
key = os.urandom(32)
src = os.path.join(SCRATCH, "plain.bin")
enc, dec = src + ".enc", src + ".dec"
for size in (0, 10, crypto.CHUNK, crypto.CHUNK * 2 + 123):
    data = os.urandom(size)
    with open(src, "wb") as f:
        f.write(data)
    crypto.encrypt_file(src, enc, key)
    crypto.decrypt_file(enc, dec, key)
    check(f"crypto roundtrip {size} bytes", open(dec, "rb").read() == data)

raw = bytearray(open(enc, "rb").read())
raw[100] ^= 1
open(enc, "wb").write(raw)
check("crypto detects tampering", expect(crypto.CorruptArchive, crypto.decrypt_file, enc, dec, key) is not None)
crypto.encrypt_file(src, enc, key)
open(enc, "wb").write(open(enc, "rb").read()[: 12 + 4 + crypto.CHUNK + 16])
check("crypto detects truncation", expect(crypto.CorruptArchive, crypto.decrypt_file, enc, dec, key) is not None)
check("crypto rejects non-archive", expect(crypto.CorruptArchive, crypto.decrypt_file, src, dec, key) is not None)

g = crypto.seal_group({"a": 1}, "correct horse")
check("group file opens with password", crypto.open_group(g, "correct horse") == {"a": 1})
check("group file rejects wrong password", expect(crypto.BadPassword, crypto.open_group, g, "nope") is not None)
check(f"local cache protect roundtrip ({sys.platform})",
      system.unprotect_local(system.protect_local(b"secret")) == b"secret")

# ======================= fake Drive =======================


class FakeDrive:
    files, mtimes, names = {}, {}, {}
    lock = threading.Lock()

    def __init__(self, *a):
        pass

    def now(self):
        return time.time()

    def create_json(self, folder, name, data):
        fid = uuid.uuid4().hex
        with self.lock:
            self.files[fid], self.mtimes[fid], self.names[fid] = json.dumps(data), time.time(), name
        return fid

    def read_json(self, fid):
        with self.lock:
            return json.loads(self.files[fid]), self.mtimes[fid], time.time()

    def write_json(self, fid, data):
        with self.lock:
            self.files[fid], self.mtimes[fid] = json.dumps(data), time.time()

    def upload_file(self, folder, name, path, progress=None):
        fid = uuid.uuid4().hex
        with self.lock:
            self.files[fid], self.mtimes[fid], self.names[fid] = open(path, "rb").read(), time.time(), name
        return fid

    def download_file(self, fid, path, progress=None):
        with open(path, "wb") as f:
            f.write(self.files[fid])

    def delete(self, fid):
        with self.lock:
            self.files.pop(fid, None)


sess_mod.Drive = FakeDrive
config.CLAIM_SETTLE_SEC = 0.3
config.STALE_SEC = 2
config.HEARTBEAT_SEC = 0.5
config.ensure_dirs()

fd = FakeDrive()
state_id = fd.create_json("f", "state.json", {"v": 1, "state": "idle", "gen": 0, "mc_version": "26.3",
                                               "online_mode": False, "world": {"current": None, "previous": None}})
group = {"client_id": "x", "client_secret": "y", "refresh_token": "z", "folder_id": "f", "state_id": state_id,
         "world_key": base64.b64encode(os.urandom(32)).decode(), "mc_version": "26.3", "group_name": "Test"}
events = []


def emit(kind, data):
    events.append((kind, data))


def laptop(name):
    s = sess_mod.Session(group, emit)
    s.me = name
    return s


def state():
    return fd.read_json(state_id)[0]


# ======================= lock / heartbeat / fencing =======================
A, B = laptop("LAPTOP-A"), laptop("LAPTOP-B")
A._claim(False)
check("A claims: running, gen 1", state()["state"] == "running" and state()["gen"] == 1 and state()["host"] == "LAPTOP-A")
e = expect(sess_mod.Busy, B._claim, False)
check("B refused while A is alive", e is not None and e.info["host"] == "LAPTOP-A" and not e.info["stale"])

snap = os.path.join(SCRATCH, "snapA")
os.makedirs(os.path.join(snap, "world"))
open(os.path.join(snap, "world", "level.dat"), "w").write("A1")
check("A uploads a world", A._upload_world(snap, "test") is True)
cur = state()["world"]["current"]
check("state points at A's world (gen 1)", cur and cur["gen"] == 1 and cur["saved_by"] == "LAPTOP-A")

A._stop_evt.clear()
threading.Thread(target=A._heartbeat, daemon=True).start()
time.sleep(2.5)
check("takeover refused while heartbeat is fresh", expect(sess_mod.Busy, B._claim, True) is not None)
A._stop_evt.set()
time.sleep(2.6)
e = expect(sess_mod.Busy, B._claim, False)
check("stale host needs explicit takeover", e is not None and e.info["stale"] is True)
B._claim(True)
check("B takes over (gen 2)", state()["host"] == "LAPTOP-B" and state()["gen"] == 2)

open(os.path.join(snap, "world", "level.dat"), "w").write("A2-late")
r = A._upload_world(snap, "late")
check("A's late save is fenced", r is False and A.fenced)
check("A's late save did not replace the world", state()["world"]["current"]["id"] == cur["id"])
check("A's late save kept as CONFLICT file", any(n.startswith("CONFLICT-") for n in FakeDrive.names.values()))

B._upload_world(snap, "b1")
w1 = state()["world"]
B._upload_world(snap, "b2")
w2 = state()["world"]
check("previous = last current", w2["previous"]["id"] == w1["current"]["id"])
check("older save deleted (only 2 kept)", w1["previous"]["id"] not in FakeDrive.files)
B._release()
check("release: idle, gen kept", state()["state"] == "idle" and state()["gen"] == 2)

C, D = laptop("LAPTOP-C"), laptop("LAPTOP-D")
res = {}


def go(s):
    try:
        s._claim(False)
        res[s.me] = "won"
    except sess_mod.Busy:
        res[s.me] = "lost"


ts = [threading.Thread(target=go, args=(s,)) for s in (C, D)]
[t.start() for t in ts]
[t.join() for t in ts]
check(f"simultaneous START: exactly one winner {res}", sorted(res.values()) == ["lost", "won"])
(C if res["LAPTOP-C"] == "won" else D)._release()

before = state()["world"]
C.restore_previous()
check("restore previous swaps the two saves", state()["world"]["current"]["id"] == before["previous"]["id"])

# ======================= world settings / new world (no server needed) =======================
W = laptop("LAPTOP-W")
clean = W.set_world_settings({"difficulty": "hard", "gamemode": "bogus", "max_players": "999",
                              "motd": "line1\nline2", "pvp": False, "keep_inventory": True})
check("settings validated (bad gamemode -> survival, max 100, one-line motd)",
      clean["gamemode"] == "survival" and clean["max_players"] == 100 and clean["motd"] == "line1 line2")
check("settings stored in Drive", state()["world_settings"]["difficulty"] == "hard")
W.request_new_world("  blockhost  ", "flat")
check("new world queued (seed trimmed)", state()["new_world"]["seed"] == "blockhost"
      and state()["new_world"]["level_type"] == "flat")
check("bad world type rejected", expect(RuntimeError, W.request_new_world, "x", "nether") is not None)
W.cancel_new_world()
check("new world cancelled", "new_world" not in state())
W._claim(False)
check("settings refused while someone hosts", expect(RuntimeError, laptop("LAPTOP-V").set_world_settings, {}) is not None)
W._release()

events.clear()
laptop("LAPTOP-E").start({"ram_gb": 1, "autosave_min": 20, "eula": False})
check("start without EULA asks for it and does not claim",
      any(k == "need_eula" for k, _ in events) and state()["state"] == "idle")

# ======================= single instance per laptop =======================
from core import system  # noqa: E402
check("own_laptop true for the first caller", system.own_laptop(config.HOME) is True)

# ======================= resume / backup of an unfinished session =======================
R = laptop("LAPTOP-R")
R._claim(False)                       # claim and leave a dirty marker, as a crash would
R._new_world = None
R._mark(True)
nonce = R.model["nonce"]
R.model = None                        # simulate the app being reopened: no live session
st = fd.read_json(state_id)[0]
check("state still shows our claim (lock not released)", st["state"] == "running" and st["nonce"] == nonce)
check("_can_resume true for our own leftover lock", R._can_resume(st) is True)
other = dict(st, nonce="someone-else", host="LAPTOP-X")
check("_can_resume false when the lock is someone else's", R._can_resume(other) is False)

# backup: an unsaved local world is moved to recovered/, never deleted
world_dir = os.path.join(config.SERVER_DIR, "world")
os.makedirs(world_dir, exist_ok=True)
open(os.path.join(world_dir, "level.dat"), "w").write("precious")
config.save_session({"nonce": nonce, "gen": st["gen"], "dirty": True,
                     "group": state_id, "new_world": None})
R.model = dict(st)
R._keep_unsaved_world()
recovered = os.path.join(config.RECOVERED_DIR)
saved = [p for p in (os.listdir(recovered) if os.path.isdir(recovered) else [])]
check("unsaved world moved to recovered/ (not deleted)",
      len(saved) == 1 and os.path.exists(os.path.join(recovered, saved[0], "world", "level.dat")))
check("backup left no world in the server dir", not os.path.isdir(world_dir))
R._release()
config.save_session(None)

# ======================= talking-villagers add-on =======================
from core import addons  # noqa: E402
os.makedirs(world_dir, exist_ok=True)
addons.apply({"talking_villagers": True})
dp = os.path.join(world_dir, "datapacks", "blockhost_villagers")
check("villager datapack installed when enabled",
      os.path.isfile(os.path.join(dp, "pack.mcmeta")) and
      os.path.isfile(os.path.join(dp, "data", "blockhost_villagers", "function", "speak.mcfunction")))
addons.apply({"talking_villagers": False})
check("villager datapack removed when disabled", not os.path.isdir(dp))
shutil.rmtree(world_dir, ignore_errors=True)

# ======================= Tailscale status (internet hosting) =======================
_sub_run, _ts_exe = mcserver.subprocess.run, mcserver.tailscale_exe


class _Out:
    def __init__(self, out): self.stdout, self.returncode = out, 0


mcserver.tailscale_exe = lambda: None
st_none = mcserver.tailscale_status()
check("tailscale: not installed reported", st_none["installed"] is False and st_none["ip"] is None)
mcserver.tailscale_exe = lambda: "tailscale"
mcserver.subprocess.run = lambda *a, **k: _Out(json.dumps({"BackendState": "Running", "Self": {
    "HostName": "GAMING-PC", "DNSName": "gaming-pc.tail1234.ts.net.", "TailscaleIPs": ["100.101.102.103", "fd7a::1"]}}))
st_on = mcserver.tailscale_status()
check("tailscale: signed in, admin-console name, IPv4 100.x",
      st_on["loggedIn"] and st_on["host"] == "gaming-pc" and st_on["ip"] == "100.101.102.103")
mcserver.subprocess.run = lambda *a, **k: _Out(json.dumps({"BackendState": "NeedsLogin", "Self": {"TailscaleIPs": []}}))
check("tailscale: needs login -> not signed in, no address", not mcserver.tailscale_status()["loggedIn"])
mcserver.subprocess.run, mcserver.tailscale_exe = _sub_run, _ts_exe
check("walkthrough_seen defaults to False", config.load_settings()["walkthrough_seen"] is False)

# ======================= several groups on one laptop =======================
config.use_dir(config.HOME)
gA = dict(group, group_name="Old Friends", state_id="state-A")
gB = dict(group, group_name="New Friends", state_id="state-B")
config.cache_group(gA)                                     # a laptop set up before v0.7
os.makedirs(os.path.join(config.HOME, "server", "world"), exist_ok=True)
check("migration: existing group adopted in place, not moved",
      config.active_group()["group_name"] == "Old Friends" and config.SERVER_DIR == os.path.join(config.HOME, "server")
      and [g["name"] for g in config.list_groups()] == ["Old Friends"])
config.add_group(gB)
check("second group gets its own folder and becomes active",
      config.active_group()["group_name"] == "New Friends"
      and config.SERVER_DIR == os.path.join(config.GROUPS_DIR, config.group_id(gB), "server")
      and len(config.list_groups()) == 2)
config.save_session({"nonce": "b", "gen": 1, "dirty": True, "group": "state-B"})
config.switch_group(config.group_id(gA))
check("switching back restores the first group's folder and marker",
      config.active_group()["group_name"] == "Old Friends" and config.load_session() is None
      and os.path.isdir(os.path.join(config.HOME, "server", "world")))
config.switch_group(config.group_id(gB))
check("each group keeps its own unfinished-session marker", (config.load_session() or {}).get("nonce") == "b")
config.add_group(gB)
check("re-joining a group doesn't duplicate it", len(config.list_groups()) == 2)
left = config.remove_active_group()
check("leaving a group keeps the other one", left and left["group_name"] == "Old Friends"
      and [g["name"] for g in config.list_groups()] == ["Old Friends"])
config.remove_active_group()
check("leaving the last group leaves none", config.active_group() is None and config.list_groups() == [])
for f in (config.REGISTRY,):
    try:
        os.remove(f)
    except OSError:
        pass
shutil.rmtree(os.path.join(config.HOME, "server"), ignore_errors=True)
shutil.rmtree(config.GROUPS_DIR, ignore_errors=True)
config.use_dir(config.HOME)

# ======================= updater =======================
from core import updater  # noqa: E402
check("version compare handles multi-digit", updater._tuple("0.10.0") > updater._tuple("0.9.9"))
check("version compare equal is not newer", not (updater._tuple("0.5.0") < updater._tuple("0.5.0")))
check("asset name chosen for this OS", bool(updater._asset_name()))
import urllib.request as _ur  # noqa: E402


def _mock_release(tag):
    import io as _io
    body = json.dumps({"tag_name": tag, "body": "notes",
                       "assets": [{"name": updater._asset_name(),
                                   "browser_download_url": "https://example/dl"}]}).encode()

    class _R(_io.BytesIO):
        headers = {"Content-Length": str(len(body))}
        def __enter__(s): return s
        def __exit__(s, *a): pass
    return lambda req, timeout=0: _R(body)


_orig = _ur.urlopen
_ur.urlopen = _mock_release("v99.0.0")
check("update offered when release is newer", (updater.check_latest() or {}).get("version") == "v99.0.0")
_ur.urlopen = _mock_release("v0.0.1")
check("no update when release is older", updater.check_latest() is None)
_ur.urlopen = _orig

# ======================= end-to-end with a real server =======================
if "--e2e" in sys.argv:
    mcserver.add_firewall_rule = lambda port: True     # no admin prompt in tests
    mcserver.firewall_rule_exists = lambda port: True
    _prep = mcserver.prepare_files

    def prep_on_test_port(*a, **k):                    # never collide with a real server on 25565
        w = _prep(*a, **k)
        props = os.path.join(config.SERVER_DIR, "server.properties")
        lines = [l for l in open(props, encoding="utf-8").read().splitlines() if not l.startswith("server-port=")]
        open(props, "w", encoding="utf-8").write(chr(10).join(lines + ["server-port=25599"]) + chr(10))
        return w
    mcserver.prepare_files = prep_on_test_port
    settings = {"ram_gb": 2, "autosave_min": 20, "eula": True}

    E = laptop("LAPTOP-E")
    t0 = time.time()
    err = expect(RuntimeError, E.start, settings)      # current save is a fake 'level.dat' -> corrupt
    check(f"corrupt world fails fast ({time.time() - t0:.0f}s)", err is not None and "damaged" in str(err)
          and time.time() - t0 < 120)
    check("lock released after failed start", state()["state"] == "idle")

    st = state()
    st["world"] = {"current": None, "previous": None}
    fd.write_json(state_id, st)
    config.save_session(None)
    E = laptop("LAPTOP-E")
    t0 = time.time()
    E.start(settings)
    check(f"real server boots ({time.time() - t0:.0f}s)", E.phase == "running" and E.server.running())
    props = open(os.path.join(config.SERVER_DIR, "server.properties"), encoding="utf-8").read()
    check("group online_mode=false applied", "online-mode=false" in props)
    time.sleep(3)
    check("save while playing", E.save_now("test") is True)
    check("server still running after the save", E.server.running())
    E.stop()
    st = state()
    check("stop: idle and world uploaded", E.phase == "idle" and st["state"] == "idle"
          and st["world"]["current"]["saved_by"] == "LAPTOP-E")
    blob = os.path.join(SCRATCH, "check.bhw")
    open(blob, "wb").write(FakeDrive.files[st["world"]["current"]["id"]])
    crypto.decrypt_file(blob, blob + ".zip", config.world_key(group))
    names = [n.replace("\\", "/") for n in zipfile.ZipFile(blob + ".zip").namelist()]
    check("uploaded archive contains world/level.dat", "world/level.dat" in names)
    check("crash marker cleared", config.load_session() is None)
    check("game rules applied live (pvp off, keep_inventory on)",
          any("pvp is now set to false" in str(d.get("line")) for k, d in events if k == "console") and
          any("keep_inventory is now set to true" in str(d.get("line")) for k, d in events if k == "console"))
    first_seed = state().get("world_info", {}).get("seed")
    check(f"seed captured ({first_seed})", bool(first_seed) and first_seed.lstrip("-").isdigit())

    # ---- NEW WORLD with a chosen seed and type ----
    old_world = state()["world"]["current"]
    E.request_new_world("blockhost", "flat")
    E = laptop("LAPTOP-E")
    E.start(settings)
    props = open(os.path.join(config.SERVER_DIR, "server.properties"), encoding="utf-8").read()
    check("new world: flat type + seed written", "level-type=minecraft" in props and ":flat" in props
          and "level-seed=blockhost" in props)
    new_seed = E.model.get("world_info", {}).get("seed")
    check(f"new world has a different seed ({new_seed})", bool(new_seed) and new_seed.lstrip("-").isdigit()
          and new_seed != first_seed)
    E.stop()
    w = state()["world"]
    check("old world kept as archive, new_world cleared", w["archive"]["id"] == old_world["id"]
          and w["previous"] is None and "new_world" not in state())
    E.restore_archive()
    check("switch back: old world is current again, new one archived",
          state()["world"]["current"]["id"] == old_world["id"] and state()["world"]["archive"]["id"] == w["current"]["id"])

shutil.rmtree(SCRATCH, ignore_errors=True)
print("\n" + ("ALL PASSED" if not failures else f"{len(failures)} FAILED: {failures}"))
sys.exit(1 if failures else 0)
