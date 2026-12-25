"""Small helper: build a black-and-white flowchart as an editable draw.io file and export it (needs the draw.io app)."""
import html
import subprocess

FONT = "fontFamily=Times New Roman;fontSize=12;fontColor=#000000;"
BOX = "rounded=0;whiteSpace=wrap;html=1;strokeColor=#000000;fillColor=#FFFFFF;strokeWidth=1;spacing=3;" + FONT
STYLE = {"box": BOX, "end": BOX.replace("fillColor=#FFFFFF", "fillColor=#E8E8E8"),
         "if": "rhombus;" + BOX.replace("spacing=3", "spacing=0"),
         "text": "text;html=1;align=center;verticalAlign=middle;strokeColor=none;fillColor=none;" + FONT}
LINE = "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;strokeColor=#000000;strokeWidth=1;endArrow=block;endFill=1;endSize=5;" + FONT
SIDE = {"t": (0.5, 0), "b": (0.5, 1), "l": (0, 0.5), "r": (1, 0.5)}


class Chart:
    def __init__(self):
        self.cells = []

    def node(self, kind, cx, cy, w, h, text, bold=False):
        i = f"c{len(self.cells) + 2}"
        t = html.escape(f"<b>{text}</b>" if bold else text)
        self.cells.append(f'<mxCell id="{i}" value="{t}" style="{STYLE[kind]}" vertex="1" parent="1">'
                          f'<mxGeometry x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return i

    def edge(self, a, b, out="b", into="t", via=()):
        (x1, y1), (x2, y2) = SIDE[out], SIDE[into]
        pts = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in via)
        pts = f'<Array as="points">{pts}</Array>' if pts else ""
        self.cells.append(f'<mxCell id="c{len(self.cells) + 2}" style="{LINE}exitX={x1};exitY={y1};entryX={x2};entryY={y2};exitDx=0;'
                          f'exitDy=0;entryDx=0;entryDy=0;" edge="1" parent="1" source="{a}" target="{b}"><mxGeometry relative="1" '
                          f'as="geometry">{pts}</mxGeometry></mxCell>')

    def label(self, x, y, text, w=30):
        self.node("text", x, y, w, 16, text)

    def save(self, out, name):
        """Write out.drawio, then .pdf, .svg and .png from it."""
        out.with_suffix(".drawio").write_text(
            f'<mxfile host="drawio"><diagram name="{name}"><mxGraphModel grid="0" page="0" math="0" shadow="0"><root>'
            '<mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(self.cells) + "</root></mxGraphModel></diagram></mxfile>")
        for fmt, extra in (("pdf", ["--crop"]), ("svg", []), ("png", ["--scale", "4"])):
            subprocess.run(["drawio", "--export", "--format", fmt, "--border", "2", *extra, "--output",
                            str(out.with_suffix("." + fmt)), str(out.with_suffix(".drawio"))], check=True, capture_output=True)
