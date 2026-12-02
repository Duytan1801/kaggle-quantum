#!/usr/bin/env python3
# soft_oomd.py — user-space OOM guard, NO ROOT REQUIRED.
#
# earlyoom clone for everything owned by $USER (all your processes: python,
# chrome, opencode agents…). Two independent triggers, both measurable by an
# unprivileged process:
#   1. PSI memory pressure (kernel's own stall signals, /proc/pressure/memory)
#   2. MemAvailable floor from /proc/meminfo
# When either holds for HOLD_S seconds it kills the biggest same-uid offender
# (SIGTERM→SIGKILL), preferring python3/octet-style workloads and never
# touching the compositor, its own ancestors, or the systemd gear.
#
# Anti-collateral design (learned from the 2026-11-09 test kill):
#   * after every kill there is a COOLDOWN_S silence: residual PSI decays over
#     ~10 s (avg10 window) and would otherwise trigger a second, pointless kill
#   * victims need RSS ≥ MIN_VICTIM_MB (wave 1 = big fish only: applets/tray
#     icons in the MB range are never touched on the first strike)
#   * if pressure genuinely persists ≥ ESCALATE_S both wave-1 windows reset:
#     small victims become eligible too (true OOM must not be unkillable)
#   * pressure OFF for RESET_OFF_S resets the escalation clock
#
# Run as a systemd --user service (soft-earlyoom.service). Poll is cheap:
# reading /proc twice a second ~<1% of one core.
#
# Env knobs (all optional):
#   SOFT_OOMD_POLL=2           loop seconds
#   SOFT_OOMD_FLOOR_MB=500     MemAvailable kill floor (KiB→MB)
#   SOFT_OOMD_PSI_SOME=25.0    kill when some.avg10 above this (%)
#   SOFT_OOMD_PSI_FULL=10.0    kill when full.avg10 above this (%)
#   SOFT_OOMD_HOLD=4           seconds the trigger must hold before acting
#   SOFT_OOMD_COOLDOWN=15      silence seconds after every kill
#   SOFT_OOMD_MIN_VICTIM_MB=150   wave-1 minimum target RSS
#   SOFT_OOMD_ESCALATE=30      sustained-pressure seconds that unlock small victims
#   SOFT_OOMD_DRYRUN=1         log what WOULD be killed, never kill
import os, re, sys, time, signal, pathlib

POLL           = float(os.environ.get("SOFT_OOMD_POLL", "2"))
FLOOR_MB       = int(os.environ.get("SOFT_OOMD_FLOOR_MB", "500"))
PSI_SOME       = float(os.environ.get("SOFT_OOMD_PSI_SOME", "25.0"))
PSI_FULL       = float(os.environ.get("SOFT_OOMD_PSI_FULL", "10.0"))
HOLD_S         = float(os.environ.get("SOFT_OOMD_HOLD", "4"))
COOLDOWN_S     = float(os.environ.get("SOFT_OOMD_COOLDOWN", "20"))
MIN_VICTIM_MB  = int(os.environ.get("SOFT_OOMD_MIN_VICTIM_MB", "150"))
ESCALATE_S     = float(os.environ.get("SOFT_OOMD_ESCALATE", "30"))
RESET_OFF_S    = float(os.environ.get("SOFT_OOMD_RESET_OFF", "30"))
PSI_SOME2      = float(os.environ.get("SOFT_OOMD_PSI_SOME2", "30.0"))
PSI_FULL2      = float(os.environ.get("SOFT_OOMD_PSI_FULL2", "15.0"))
DRYRUN         = os.environ.get("SOFT_OOMD_DRYRUN", "0") == "1"
LOG            = os.environ.get(
    "SOFT_OOMD_LOG",
    os.path.expanduser("~/Downloads/opencode/harness/soft_oomd.log"))
UID            = os.getuid()
MYPID          = os.getpid()
PROTECT = set(os.environ.get("SOFT_OOMD_PROTECT",
    "gnome-shell cinnamon Xorg Xwayland pipewire pulseaudio systemd"
    " systemd-resolved soft_oomd opencode soft-earlyoom upowerd").split())
PREFER  = set(os.environ.get("SOFT_OOMD_PREFER",
    "python3 python python3.12 python3.11 octet stress-ng").split())

ANCESTORS = set()
_pid = MYPID
for _ in range(16):
    try:
        data = pathlib.Path(f"/proc/{_pid}/stat").read_text()
        ppid = int(data[data.rfind(")") + 2:].split()[1])
        ANCESTORS.add(ppid); _pid = ppid
        if ppid <= 1: break
    except Exception: break

def log(msg):
    line = time.strftime("%F %T") + " soft_oomd: " + msg
    try:
        with open(LOG, "a") as f: f.write(line + "\n")
    except Exception: pass
    print(line, file=sys.stderr, flush=True)

def read_meminfo():
    d = {}
    try:
        for line in pathlib.Path("/proc/meminfo").read_text().splitlines():
            k, _, rest = line.partition(":")
            d[k] = int(rest.split()[0]) if rest.split() else 0
    except Exception: pass
    return d

RX = re.compile(r"avg10=([\d.]+)")
def read_psi():
    out = {"some": None, "full": None}
    try:
        for line in pathlib.Path("/proc/pressure/memory").read_text().splitlines():
            kind, _, rest = line.partition(" ")
            m = RX.search(rest)
            if m and kind in out: out[kind] = float(m.group(1))
    except Exception: pass
    return out

def is_ancestor_of_me(pid):
    p, seen = pid, set()
    while p > 1 and p not in seen:
        seen.add(p)
        try:
            data = pathlib.Path(f"/proc/{p}/stat").read_text()
            p = int(data[data.rfind(")") + 2:].split()[1])
        except Exception: return False
        if p == MYPID: return True
    return False

def candidates(min_mb):
    out = []
    for d in pathlib.Path("/proc").iterdir():
        if not d.name.isdigit(): continue
        pid = int(d.name)
        if pid == MYPID or pid in ANCESTORS or is_ancestor_of_me(pid): continue
        try:
            name = uid = rss = None
            for line in (d / "status").read_text().splitlines():
                if   line.startswith("Name:"):  name = line.split(None, 1)[1].strip()
                elif line.startswith("Uid:"):   uid  = int(line.split()[1])
                elif line.startswith("VmRSS:"): rss  = int(line.split()[1])
            if uid != UID or not name: continue
            try: score = int((d / "oom_score").read_text())
            except Exception: score = 0
        except Exception: continue
        if name in PROTECT: continue
        out.append((pid, name, (rss or 0) * 1024, score))
    out = [c for c in out if c[2] >= min_mb * 2**20]
    return out

def pick(cands):
    """prefer=true python-ish workloads when comparable; else worst oom_score."""
    if not cands: return None
    best = max(cands, key=lambda c: (c[3], c[2]))
    best_pref = [c for c in cands if c[1] in PREFER]
    if best_pref and best[1] not in PREFER:
        bp = max(best_pref, key=lambda c: (c[3], c[2]))
        if bp[3] >= 0.25 * max(best[3], 1):
            return bp
    return best

def kill(pid, name, rss, score):
    msg = f"KILL pid={pid} name={name} rss_MB={rss // 2**20} oom_score={score}"
    if DRYRUN:
        log("DRYRUN would " + msg); return
    log(msg)
    try: os.kill(pid, signal.SIGTERM)
    except Exception: return
    for _ in range(10):
        time.sleep(0.3)
        if not pathlib.Path(f"/proc/{pid}").exists(): return
    try: os.kill(pid, signal.SIGKILL)
    except Exception: pass

def main():
    log(f"armed uid={UID} floor={FLOOR_MB}MB psi_some={PSI_SOME}% "
        f"psi_full={PSI_FULL}% hold={HOLD_S}s cooldown={COOLDOWN_S}s "
        f"min_victim={MIN_VICTIM_MB}MB escalate={ESCALATE_S}s dryrun={DRYRUN} "
        f"ancestors={sorted(ANCESTORS)}")
    hot_since = None          # current trigger start (fresh hold each storm)
    hot_total = 0.0           # cumulative ON time → escalation clock
    wave_idx   = 0            # kills during the current pressure storm
    last_off  = time.time()
    cooldown_until = 0.0
    last_heartbeat = time.time()
    while True:
        time.sleep(POLL)
        now = time.time()
        try:
            mi, psi = read_meminfo(), read_psi()
            avail = mi.get("MemAvailable", 1 << 60) // 1024
            trig = (avail < FLOOR_MB
                    or (psi["some"] is not None and psi["some"] > PSI_SOME)
                    or (psi["full"] is not None and psi["full"] > PSI_FULL))
            if trig:
                if hot_since is None:
                    hot_since = now
                    if now >= cooldown_until:
                        log(f"pressure ON avail={avail}MB psi={psi} "
                            f"cum_on={hot_total:.0f}s")
                hot_total += POLL              # each loop tick ≈ POLL of ON time
                if now < cooldown_until:
                    continue                      # PSI decay window: stay silent
                if now - hot_since < HOLD_S:
                    continue                      # hold window
                if hot_total >= ESCALATE_S:
                    min_mb = 0                    # wave 3+: sustained → small OK
                else:
                    min_mb = MIN_VICTIM_MB        # wave 1-2: big fish only
                wave_barrier_ok = (avail < FLOOR_MB
                                   or (psi["some"] or 0) > PSI_SOME2
                                   or (psi["full"] or 0) > PSI_FULL2)
                if wave_idx >= 1 and not wave_barrier_ok:
                    log(f"wave{wave_idx} gate: mild ({psi}, avail={avail}MB) "
                        "→ holding, re-check in 8s")
                    cooldown_until = now + 8      # soft re-arm, no action
                    hot_since = None
                    continue
                c = pick(candidates(min_mb))
                if c:
                    kill(*c)
                    wave_idx += 1
                    cooldown_until = time.time() + COOLDOWN_S
                    hot_since = None              # re-require a fresh hold
                else:
                    if avail < FLOOR_MB:
                        log(f"NO candidate ≥ {min_mb}MB and avail={avail}MB — "
                            "escalating victims on next pass")
                        hot_total = ESCALATE_S + 1
                    hot_since = None              # attend, re-hold
            else:
                if hot_since:
                    log(f"pressure bounce {psi} avail={avail}MB")
                if now - last_off > RESET_OFF_S:
                    hot_total = 0.0               # long calm → de-escalate
                    wave_idx = 0                  # and reset the wave counter
                hot_since = None
                last_off = now
            if now - last_heartbeat > 3600:
                log(f"heartbeat alive avail={avail}MB psi={psi}")
                last_heartbeat = now
        except Exception as e:
            log("loop error: " + repr(e))

if __name__ == "__main__":
    main()
