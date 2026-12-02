"""Fixed-step authoritative simulation for the endless sled route."""
ENGINE_VERSION = 3
STEP_MS = 50
ROW = 1200
LANES = (-480, 0, 480)


def mix(seed, row):
    value = (seed ^ (row * 2654435761)) & 0xFFFFFFFF
    value = ((value ^ (value >> 16)) * 0x7FEB352D) & 0xFFFFFFFF
    return (value ^ (value >> 15)) & 0xFFFFFFFF


def objects(seed, row):
    if row < 2:
        return []
    bits = mix(seed, row)
    safe = mix(seed, row // 4) % 3
    if row % 4 == 0:
        safe = 1  # At a block boundary either outer lane is a single swipe away.
    drops = []
    remaining = [lane for lane in range(3) if lane != safe]
    progress = row * ROW
    if row > 3 and row % 7 != 0:
        drops.append(("barrier" if bits & 8 else "log", remaining[bits % 2], progress))
        if row > 24 and bits % 7 < 2:
            drops.append(("log", remaining[1-bits % 2], progress))
    if row % 32 == 3:
        drops.extend(("flake", safe, progress+offset) for offset in (-320,0,320))
    elif row % 23 == 12:
        drops.append(("rocket",safe,progress))
    elif bits % 5 < 3:
        drops.append(("gift",safe,progress))
    return drops


def initial():
    return dict(tick=0, distance=0, x=0, lane=1, jump=0, lives=3, boost=0, immune=0,
                gifts=0, activity=0, last=1)


def step(state, seed, control):
    if not state["lives"]:
        return []
    events = []
    lane = control & 3
    if lane != state["lane"] or control & 4 and not state["last"] & 4:
        state["activity"] = 160
    if control & 4 and not state["last"] & 4 and not state["jump"] and not state["boost"]:
        state["jump"] = 16
        events.append("jump")
    state["last"] = control
    state["lane"] = lane
    state["tick"] += 1
    dx = LANES[lane] - state["x"]
    state["x"] += min(108, max(-108, dx))
    state["jump"] = max(0, state["jump"]-1)
    state["immune"] = max(0, state["immune"]-1)
    if state["boost"] == 1:
        state["immune"] = max(state["immune"], 10)
    state["boost"] = max(0, state["boost"]-1)
    speed = min(58, 42+state["distance"]//75000)
    if state["boost"]:
        speed += min(30, (110-state["boost"])*5, state["boost"]*5)
    start = state["distance"]
    end = start+speed
    state["distance"] = end
    for row in range(max(2, (start-320)//ROW), (end+320)//ROW+1):
        for kind, at_lane, position in objects(seed, row):
            if not start < position <= end or abs(state["x"]-LANES[at_lane]) > 195:
                continue
            if kind in ("log","barrier"):
                safe = state["boost"] or state["immune"] or kind == "log" and 4 <= state["jump"] <= 13
                if not safe:
                    state["lives"] -= 1
                    state["immune"] = 26
                    events.append("hit")
            elif kind == "rocket" and not state["boost"]:
                state["boost"] = 110
                events.append("rocket")
            elif not state["boost"] and state["jump"] < 11:
                if kind == "gift":
                    state["gifts"] += 1
                events.append(kind)
    return events
