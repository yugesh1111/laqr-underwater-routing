"""Adds/refreshes the 'PDFs to download' sheet in the literature-survey master workbook.
Titles are the publishers' registered titles (Crossref, checked 23 Nov 2026; see docs/literature_survey/link_check_2026-11-23.md;
Hydrocast checked on Crossref 27 Nov 2026)."""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

P = 'docs/literature_survey/literature_survey_IF5plus.xlsx'
IEEE = 'IEEE Xplore (college login)'
rows = [
 # priority, why, year, title, authors, venue, doi, free link, access, save as
 ('1 - Required', 'New primary competitor; we must re-implement it in ns-3', 2026,
  'Efficient Opportunistic Routing in UASNs Using Dual-Time-Scale Learning: Fast LNB-2 and Slow Q-Learning (LQ-T2OR)',
  'W. Xie, X. Shen, J. Wang, L. Sun, Y. Yan, H. Wang', 'IEEE Trans. Green Commun. Netw., vol. 10, pp. 3527-3540', '10.1109/TGCN.2026.3707821', '', IEEE, 'LQT2OR_TGCN2026.pdf'),
 ('1 - Required', 'Same claim as ours (link-quality RL routing) in QLFR\'s own journal; novelty must be stated against it', 2026,
  'Link Quality-Aware Routing Protocol for Underwater Wireless Sensor Networks: A Reinforcement Learning Approach (LQARP)',
  '(see IEEE Xplore)', 'IEEE Internet Things J., vol. 13, pp. 39561-39576', '10.1109/JIOT.2026.3706332', '', IEEE, 'LQARP_JIOT2026.pdf'),
 ('1 - Required', 'Base paper, final IEEE version (we have the arXiv copy)', 2021,
  'Anypath Routing Protocol Design via Q-Learning for Underwater Sensor Networks (QLFR)',
  'Y. Zhou, T. Cao, W. Xiang', 'IEEE Internet Things J., vol. 8, no. 10', '10.1109/JIOT.2020.3042901', 'https://arxiv.org/pdf/2002.09623', IEEE + '; arXiv free', 'QLFR_IEEE_JIOT2020.3042901.pdf'),
 ('2 - Recommended', 'Recent RL routing with power control in IoTJ; related work and possible extra baseline', 2026,
  'Intelligent Reinforcement-Learning Routing Protocol With Integrated Power Control for Underwater Acoustic Sensor Networks (IR2P)', '(see IEEE Xplore)', 'IEEE Internet Things J., 2026', '10.1109/JIOT.2026.3661284', '', IEEE, 'IR2P_JIOT2026.pdf'),
 ('2 - Recommended', 'Multi-objective Q-learning routing, IoTJ 2026; related work', 2026,
  'Pareto-Constrained Q-Learning Routing Protocol for Underwater Wireless Sensor Networks', '(see IEEE Xplore)', 'IEEE Internet Things J., 2026 (early access)', '10.1109/JIOT.2026.3746298', '', IEEE, 'ParetoQ_JIOT2026.pdf'),
 ('2 - Recommended', 'Void-avoidance opportunistic routing, IoTJ 2026; related work', 2026,
  'Dynamic Virtual Heat Fields for Void-Avoidance Opportunistic Routing in UASNs (DVHVOR)', '(see IEEE Xplore)', 'IEEE Internet Things J., 2026', '10.1109/JIOT.2026.3677469', '', IEEE, 'DVHVOR_JIOT2026.pdf'),
 ('2 - Recommended', 'Cross-layer opportunistic routing with suppression, IoTJ 2026; related work', 2026,
  'Time-Reversal Cross-Layer Opportunistic Routing Protocol for Reliable Internet of Underwater Things (HRT-TCOR)', '(see IEEE Xplore)', 'IEEE Internet Things J., 2026', '10.1109/JIOT.2025.3646705', '', IEEE, 'HRTTCOR_JIOT2026.pdf'),
 ('2 - Recommended', 'Link quality + stability routing, Computer Networks 2026 (target journal)', 2026,
  'LQSLR: A link quality and stability based layered routing protocol for underwater acoustic networks', '(see ScienceDirect)', 'Computer Networks, 2026', '10.1016/j.comnet.2026.112717', '', 'ScienceDirect (college login)', 'LQSLR_ComNet2026.pdf'),
 ('2 - Recommended', 'Game-theoretic relay-set selection, IEEE TCOM; related work on candidate sets', 2025,
  'Bargaining Game-Based Opportunistic Routing Protocol for Underwater Sensor Networks', '(see IEEE Xplore)', 'IEEE Trans. Commun., 2025', '10.1109/TCOMM.2025.3571905', '', IEEE, 'BargainOR_TCOM2025.pdf'),
 ('2 - Recommended', 'RL candidate-set sizing (closest idea to our per-hop list sizing), IEEE TMC', 2025,
  'Environment-Tolerant Trust Opportunity Routing Based on Reinforcement Learning for Internet of Underwater Things', '(see IEEE Xplore)', 'IEEE Trans. Mobile Comput., 2025', '10.1109/TMC.2025.3540774', '', IEEE, 'TrustOR_TMC2025.pdf'),
 ('2 - Recommended', 'Same group as QLAR; listening mechanism without control packets', 2026,
  'Cross-Layer Cooperative Design of Network Coding and Distributed Opportunistic Routing for Underwater Acoustic Sensor Networks (ORENC)', '(see IEEE Xplore)', 'IEEE Sensors J., vol. 26, 2026', '10.1109/JSEN.2025.3633275', '', IEEE, 'ORENC_JSEN2026.pdf'),
 ('3 - From IEEE ComSoc digest Aug 2026', 'Data-driven acoustic channel simulator; cite next to our measured-channel section', 2026,
  'Underwater Acoustic Channel Simulator Based on Transferable Generative Adversarial Network',
  'M. Zhou, Y. Zakharov, J. Wang, H. Sun, J. Zhang', 'IEEE Trans. Cogn. Commun. Netw., vol. 12, pp. 9367-9382', '10.1109/TCCN.2026.3705810', '', IEEE, 'UWAChannelGAN_TCCN2026.pdf'),
 ('3 - From IEEE ComSoc digest Aug 2026', 'Secure/trust routing in UWSNs; related work (out of scope for comparison)', 2026,
  'Explainable AI-Driven Intrusion Detection and Blockchain-Based Trust Evolution for Secure Routing in Underwater Sensor Networks',
  'V.P. Tharun Krisshna, M. Lalith Kishore, R. S. Vignesh, T. V. Padmavathy', 'IEEE Open J. Commun. Soc., vol. 7, pp. 9352-9374', '10.1109/OJCOMS.2026.3717107', 'https://doi.org/10.1109/OJCOMS.2026.3717107', 'Open access', 'XAITrust_OJCOMS2026.pdf'),
 ('3 - From IEEE ComSoc digest Aug 2026', 'Multi-agent RL energy-efficient routing (IoT), same journal as LQ-T2OR; related work', 2026,
  'Multi-Agent Deep Contrastive Reinforcement Learning-Based Energy-Efficient Routing for Internet of Things',
  'Y. Wang, F. Shang, J. Lei, Y. Li', 'IEEE Trans. Green Commun. Netw., vol. 10, pp. 3298-3311', '10.1109/TGCN.2026.3700255', '', IEEE, 'MADCRL_TGCN2026.pdf'),
 ('4 - Already have / open access', '2025 competitor; implemented as baseline (PDF received)', 2025,
  'A Q-Learning-Based Link-Aware Routing Protocol for Underwater Wireless Sensor Networks (QLAR)', 'X. Li, Y. Wu, M. Zhu, J. Ren', 'J. Mar. Sci. Eng., 13(12), 2374', '10.3390/jmse13122374', 'https://www.mdpi.com/2077-1312/13/12/2374/pdf', 'Open access (received)', 'QLAR_JMSE2025.pdf'),
 ('4 - Already have / open access', 'Measured channel dataset used in our paper', 2026,
  'Underwater Acoustic Channel Library', 'Z. Li, M. Chitre, D. A. Cuji, J. Preisig, A. C. Singer, M. Stojanovic, P. van Walree', 'arXiv:2609.03207; data Zenodo', '10.5281/zenodo.21287414', 'https://arxiv.org/pdf/2609.03207', 'Open access', 'UWAChannelLibrary_arXiv2026.pdf'),
 ('4 - Already have / open access', 'Q-learning energy/depth/link-quality reward; related work', 2026,
  'A Q-Learning-Based Distributed Energy-Efficient Routing Protocol in UASNs (QDER)', '(see MDPI)', 'Entropy 28(3) 346', '10.3390/e28030346', 'https://www.mdpi.com/1099-4300/28/3/346/pdf', 'Open access', 'QDER_Entropy2026.pdf'),
 ('4 - Already have / open access', 'Survey with performance-evaluation perspective; cite for positioning', 2026,
  'Survey of underwater networking performance evaluation (npj Wireless Technology)', '(see Nature)', 'npj Wireless Technology, Nov 2026', '', 'https://www.nature.com/articles/s44459-026-00091-6.pdf', 'Open access', 'npj_survey2026.pdf'),
 ('5 - Classic baselines', 'Depth-based routing baseline (implemented)', 2008,
  'DBR: Depth-Based Routing for Underwater Sensor Networks', 'H. Yan, Z. Shi, J.-H. Cui', 'NETWORKING 2008, LNCS', '10.1007/978-3-540-79549-0_7', '', 'Springer (college login)', 'DBR_Yan2008.pdf'),
 ('5 - Classic baselines', 'First Q-learning UASN routing (implemented in Python)', 2010,
  'QELAR: A Machine-Learning-Based Adaptive Routing Protocol for Energy-Efficient and Lifetime-Extended Underwater Sensor Networks', 'T. Hu, Y. Fei', 'IEEE Trans. Mobile Comput., 2010', '10.1109/TMC.2010.28', '', IEEE, 'QELAR_Hu2010.pdf'),
 ('5 - Classic baselines', 'Forwarder set restricted to mutually audible nodes (closest prior work to audibility gating, Sec. VI)', 2010,
  'Pressure Routing for Underwater Sensor Networks (Hydrocast)', 'U. Lee, P. Wang, Y. Noh, L. F. M. Vieira, M. Gerla, J.-H. Cui', 'IEEE INFOCOM 2010, pp. 1-9', '10.1109/INFCOM.2010.5461986', '', IEEE, 'Hydrocast_INFOCOM2010.pdf'),
 ('5 - Classic baselines', 'RL multi-path routing with channel awareness', 2019,
  'CARMA: Channel-Aware Reinforcement Learning-Based Multi-Path Adaptive Routing for Underwater Wireless Sensor Networks', 'V. Di Valerio et al.', 'IEEE J. Sel. Areas Commun., 2019', '10.1109/JSAC.2019.2933968', 'https://ece.northeastern.edu/fac-ece/basagni/papers/DiValerioLPPSB19.pdf', 'Free copy', 'CARMA_JSAC2019.pdf'),
]

wb = openpyxl.load_workbook(P)
if 'PDFs to download' in wb.sheetnames:
    del wb['PDFs to download']
ws = wb.create_sheet('PDFs to download', 1)
ws['A1'] = 'PDFs needed for the LAQR-E paper (click the DOI link; IEEE papers need the college IEEE Xplore login: open on campus or via the library proxy, then click PDF). Save with the given file name.'
ws.merge_cells('A1:L1'); ws['A1'].font = Font(bold=True); ws['A1'].alignment = Alignment(wrap_text=True)
ws.row_dimensions[1].height = 32
hdr = ['#', 'Priority', 'Why we need it', 'Year', 'Title', 'Authors', 'Venue', 'DOI link', 'Free / open link', 'Access', 'Save as', 'Status']
ws.append([]); ws.append(hdr)
fill = PatternFill('solid', fgColor='1F4E78')
for c in ws[3]:
    c.font = Font(bold=True, color='FFFFFF'); c.fill = fill; c.alignment = Alignment(wrap_text=True, vertical='center')
colors = {'1': 'F8CBAD', '2': 'FFE699', '3': 'DDEBF7', '4': 'C6EFCE', '5': 'EDEDED'}
for i, (pr, why, yr, ti, au, ve, doi, free, acc, save) in enumerate(rows, 1):
    link = f'https://doi.org/{doi}' if doi else ''
    status = 'Have' if 'received' in acc else 'To download'
    ws.append([i, pr, why, yr, ti, au, ve, link, free, acc, save, status])
    r = ws.max_row
    for col in (8, 9):
        c = ws.cell(r, col)
        if c.value:
            c.hyperlink = c.value; c.font = Font(color='0563C1', underline='single')
    for c in ws[r]:
        c.alignment = Alignment(wrap_text=True, vertical='top')
        c.fill = PatternFill('solid', fgColor=colors[pr[0]])
for col, w in zip(range(1, 13), [4, 18, 40, 6, 55, 30, 32, 36, 36, 22, 28, 12]):
    ws.column_dimensions[get_column_letter(col)].width = w
ws.freeze_panes = 'A4'
wb.save(P)
print('rows', len(rows))
