"""QLFR with plain retries: an added baseline for LAQR-E v6 (docs/41, section 5).

The base paper says in Sec. II that a packet is sent again only if no candidate has received it. Its Algorithm 1 and Eqs. (23)-(26) have no
such step (no timer, no limit), so "QLFR (base paper)" sends each packet once per hop. This baseline adds the smallest rule that does it: a node
that hears none of its candidates forward the packet sends it again, up to 3 times, with the same waits as LAQR-E v6. Nothing else is added:
no notices, no open copies, no sparse beacons; the list and its order are QLFR's.
Usage: the options of paper_tests.py, e.g. python3 ns3_port/qlfr_retries.py --ns3 NS3_DIR --kv 0.05,3 --seeds 510-519 --out FILE.csv
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paper_tests  # noqa: E402

NAME = "QLFR + 3 retries"
ARGS = "--protocol=qlfr --pdrTh=0.95 --retx=3 --ackWait=0.5 --retxJitter=1"

if __name__ == "__main__":
    paper_tests.MORE[NAME] = ARGS
    sys.argv += ["--only", NAME]
    sys.exit(paper_tests.main())
