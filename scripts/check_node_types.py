"""Checks the movement in a laqr-sim trace written with --deploy=1 (docs/36).

Usage: check_node_types.py moored TRACE
       check_node_types.py mixed TRACE nVehicles vehicleSpeed current
"moored": only relays move, and each stays within the length of its cable of where it started.
"mixed" (all relays floating, the first nVehicles sources are vehicles): buoys and the other sources never move, vehicles never
exceed their speed, floating relays never exceed the current's peak speed and keep their depth. (The true peak of the current
field is 1.6% above its nominal value where a meander widens, so 2% is allowed.)
Exit code 0 if every rule holds. The trace holds a new position only after a node has moved 0.5 m.
"""
import math
import sys


def read(path):
    start, role, steps, area = {}, {}, {}, 500.0
    for line in open(path):
        f = line.strip().split(",")
        if line.startswith("# laqr-sim"):
            area = float(line.split("area=")[1].split()[0])
        elif f[0] == "N":
            start[int(f[1])], role[int(f[1])] = tuple(map(float, f[3:6])), f[2]
            steps[int(f[1])] = [(0.0, start[int(f[1])])]
        elif f[0] == "P":
            steps[int(f[2])].append((float(f[1]), tuple(map(float, f[3:6]))))
    return start, role, steps, area


def flat(a, b, area):
    """Horizontal distance; a floating node that leaves on one side enters on the other."""
    dx = abs(a[0] - b[0])
    return math.hypot(min(dx, area - dx), a[1] - b[1])


def main():
    mode, path = sys.argv[1:3]
    start, role, steps, area = read(path)
    moved = {i for i in steps if len(steps[i]) > 1}
    bad = []
    if mode == "moored":
        bad += [f"{role[i]} {i} moved" for i in moved if role[i] != "sensor"]
        far = {i: max(math.dist(q[:2], start[i][:2]) for _, q in steps[i]) for i in moved}
        bad += [f"relay {i} left its cable" for i in far if far[i] > area - min(q[2] for _, q in steps[i]) + 1]
        text = f"{len(moved)} of {sum(r == 'sensor' for r in role.values())} relays moved, farthest {max(far.values(), default=0):.0f} m"
    else:
        n, speed, current = int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
        fast = {}
        for i in moved:
            fast[i] = max((math.hypot(flat(q, p, area), q[2] - p[2]) / (t - s)) for (s, p), (t, q) in zip(steps[i], steps[i][1:]))
            if role[i] == "sink" or (role[i] == "source" and i >= n):
                bad.append(f"{role[i]} {i} moved")
            elif fast[i] > (speed if i < n else current) * 1.02:
                bad.append(f"node {i}: {fast[i]:.2f} m/s")
            elif i >= n and any(abs(q[2] - start[i][2]) > 0.01 for _, q in steps[i]):
                bad.append(f"floating relay {i} changed depth")
        if not set(range(n)) <= moved:
            bad.append("a vehicle did not move")
        drift = [fast[i] for i in moved if i >= n]
        text = f"{n} vehicles at up to {max(fast[i] for i in range(n)):.2f} m/s, {len(drift)} floating relays at up to {max(drift, default=0):.2f} m/s"
    print(text if not bad else f"{len(bad)} errors: " + "; ".join(bad[:3]))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
