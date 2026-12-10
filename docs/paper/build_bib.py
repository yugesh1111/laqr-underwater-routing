"""Build overleaf/refs.bib from publisher metadata: every entry with a DOI is fetched from Crossref, not typed.

Usage: python3 docs/paper/build_bib.py      (needs internet access to api.crossref.org)
"""

import re
import time
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent / "overleaf" / "refs.bib"
UA = {"User-Agent": "underwater-paper-bib/1.0"}

DOIS = {
    "zhou2021qlfr": "10.1109/JIOT.2020.3042901",
    "hu2010qelar": "10.1109/TMC.2010.28",
    "yan2008dbr": "10.1007/978-3-540-79549-0_7",
    "xie2006vbf": "10.1007/11753810_111",
    "akyildiz2005uasn": "10.1016/j.adhoc.2005.01.004",
    "stojanovic2007capacity": "10.1145/1347364.1347373",
    "riley2010ns3": "10.1007/978-3-642-12331-3_2",
    "guo2025aquasimfg": "10.1109/JIOT.2025.3571022",
    "biswas2005exor": "10.1145/1080091.1080108",
    "lee2010hydrocast": "10.1109/INFCOM.2010.5461986",
    "divalerio2019carma": "10.1109/JSAC.2019.2933968",
    "noh2013vapr": "10.1109/TMC.2012.53",
    "ordt2023directional": "10.1109/JIOT.2023.3267880",
    "huang2021tsor": "10.1109/TWC.2021.3082080",
    "bhorkar2012adaptor": "10.1109/TNET.2011.2159844",
    "srinivasan2010kappa": "10.1145/1859995.1860032",
    "srinivasan2008beta": "10.1145/1460412.1460416",
    "wang2014linkcorrelation": "10.1109/TWC.2014.2329568",
    "zhou2018costaware": "10.24963/ijcai.2018/448",
    "decouto2003etx": "10.1145/938985.939000",
    "li2018pro": "10.1109/TNET.2018.2852220",
    "naderi2026candidates": "10.1016/j.comnet.2026.112123",
    "basalamah2012correlation": "10.1109/infcom.2012.6195754",
    "zhang2008biased": "10.4108/icst.wicon2008.4882",
    "darehshoorzadeh2011candidate": "10.1016/j.comnet.2011.06.009",
    "cacciapuoti2010candidate": "10.1109/glocom.2010.5683490",
    "pathdiversity2018": "10.3390/s18041293",
    "nourzad2024dsee": "10.1109/icmlcn59089.2024.10624789",
    "wcnc2026redundancy": "10.1109/wcnc65185.2026.11555135",
    "zhang2025serviceaware": "10.1016/j.comnet.2024.110986",
    "li2025linkaware": "10.3390/jmse13122374",
    "khoshvaght2025qtru": "10.1016/j.engappai.2025.110753",
    "sqmcr2024": "10.1109/access.2024.3391386",
    "wang2025bargaining": "10.1109/tcomm.2025.3571905",
    "zhu2024reliablecluster": "10.1016/j.comnet.2024.110622",
    "du2026lqslr": "10.1016/j.comnet.2026.112717",
    "zradgui2025lightweight": "10.1109/commnet68224.2025.11288881",
    "evaor2025": "10.1109/iscc65549.2025.11326454",
    "efrl2026": "10.1109/infocom59046.2026.11571314",
    "upncmac2025": "10.1109/jiot.2025.3611652",
    "zhu2025interference": "10.1145/3724121",
    "huang2025delayaware": "10.1109/jiot.2025.3595133",
    "racamac2026": "10.3390/app162010033",
    "edorq2020": "10.3390/s20041025",
    "walls2015cooperative": "10.1145/2831296.2831335",
    "cheng2008silent": "10.1109/TVT.2007.912142",
    "montanari2024ranging": "10.1016/j.comnet.2024.110430",
    "niculescu2001aps": "10.1109/GLOCOM.2001.965964",
}

# Entries without a DOI (well-known references; details checked against the publishers' pages)
MANUAL = r"""
@inproceedings{vanhasselt2010double,
  author    = {van Hasselt, Hado},
  title     = {Double {Q}-learning},
  booktitle = {Advances in Neural Information Processing Systems 23 (NIPS 2010)},
  pages     = {2613--2621},
  year      = {2010}
}

@misc{ns3uan,
  author       = {{ns-3 project}},
  title        = {{UAN} Framework, ns-3 Model Library (ns-3.44)},
  howpublished = {\url{https://www.nsnam.org/docs/models/html/uan.html}},
  year         = {2025}
}

@inproceedings{kveton2015cascading,
  author    = {Kveton, Branislav and Szepesv{\'a}ri, Csaba and Wen, Zheng and Ashkan, Azin},
  title     = {Cascading Bandits: Learning to Rank in the Cascade Model},
  booktitle = {Proceedings of the 32nd International Conference on Machine Learning (ICML)},
  series    = {PMLR},
  volume    = {37},
  pages     = {767--776},
  year      = {2015}
}

@inproceedings{kveton2015combcascade,
  author    = {Kveton, Branislav and Wen, Zheng and Ashkan, Azin and Szepesv{\'a}ri, Csaba},
  title     = {Combinatorial Cascading Bandits},
  booktitle = {Advances in Neural Information Processing Systems 28 (NIPS)},
  pages     = {1450--1458},
  year      = {2015}
}

@misc{kaluguri2026noisy,
  author       = {Kaluguri, Yashaswini and Karamchandani, Nikhil},
  title        = {Cascading Bandits with Noisy Observations: Algorithms and Regret Bounds},
  howpublished = {arXiv:2610.29381},
  year         = {2026}
}
"""


def fetch(doi):
    url = f"https://api.crossref.org/works/{doi}/transform/application/x-bibtex"
    for attempt in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read().decode()
        except Exception as e:
            err = e
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"{doi}: {err}")


def main():
    entries = []
    for key, doi in DOIS.items():
        bib = fetch(doi).strip().replace("&amp;", r"\&").replace("\u2032", "'")
        kind = re.match(r"^@(\w+)\{", bib).group(1)
        bib = re.sub(r"^@\w+\{[^,]*,", f"@{kind}{{{key},", bib, count=1)
        entries.append(bib)
        print("ok", key)
        time.sleep(0.5)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        "% Generated by docs/paper/build_bib.py from Crossref (publisher metadata). Do not edit by hand.\n\n"
        + "\n\n".join(entries)
        + "\n"
        + MANUAL
    )
    print(f"wrote {OUT} ({len(entries)} DOI entries + manual entries)")


if __name__ == "__main__":
    main()
