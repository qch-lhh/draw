import streamlit as st
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from io import BytesIO
import re

st.set_page_config(page_title="Protein Peptide Mapper", layout="wide")

st.title("🧬 Protein Peptide Coverage Mapper (Publication Version)")

# ----------------------------
# FASTA upload
# ----------------------------
uploaded_file = st.file_uploader("Upload FASTA file (optional)", type=["fasta", "fa"])

def parse_fasta(file):
    text = file.read().decode("utf-8")
    seq = "".join([line.strip() for line in text.splitlines() if not line.startswith(">")])
    return seq.upper()

# ----------------------------
# sequence input
# ----------------------------
sequence_input = st.text_area("Or paste protein sequence", height=180)

sequence = ""
if uploaded_file:
    sequence = parse_fasta(uploaded_file)
elif sequence_input:
    sequence = re.sub(r"[^A-Za-z]", "", sequence_input).upper()

# ----------------------------
# mode
# ----------------------------
mode = st.radio("Mapping mode", ["Peptide sequences", "Position ranges"])

regions = []

# ----------------------------
# peptide mode
# ----------------------------
if mode == "Peptide sequences":
    peptide_input = st.text_area("Peptides (one per line)", height=150)

    if sequence and peptide_input:
        for pep in peptide_input.splitlines():
            pep = re.sub(r"[^A-Za-z]", "", pep).upper()
            if not pep:
                continue
            start = sequence.find(pep)
            if start != -1:
                regions.append((start+1, start+len(pep)))
            else:
                st.warning(f"Not found: {pep}")

# ----------------------------
# range mode
# ----------------------------
else:
    range_input = st.text_area("Ranges (start-end per line)", height=150)

    for line in range_input.splitlines():
        try:
            s, e = line.split("-")
            regions.append((int(s), int(e)))
        except:
            pass

# ----------------------------
# parameters
# ----------------------------
cols = st.slider("Amino acids per row", 10, 100, 30)
fontsize = st.slider("Font size", 6, 16, 9)
color = st.color_picker("Highlight color", "#FF0000")

# ----------------------------
# plot function
# ----------------------------
def plot(sequence, regions):
    rows = (len(sequence) + cols - 1) // cols
    fig, ax = plt.subplots(figsize=(cols*0.35, rows*0.55 + 1.5))

    for i, aa in enumerate(sequence):
        pos = i + 1
        row = i // cols
        col = i % cols
        y = rows - row - 1

        hit = any(s <= pos <= e for s, e in regions)

        if hit:
            ax.add_patch(Rectangle((col, y), 1, 1, color=color))

        ax.add_patch(Rectangle((col, y), 1, 1, fill=False, edgecolor="lightgray", linewidth=0.5))

        ax.text(col+0.5, y+0.5, aa, ha="center", va="center", fontsize=fontsize)

    ax.set_xlim(0, cols)
    ax.set_ylim(-1, rows)
    ax.axis("off")

    return fig

# ----------------------------
# run
# ----------------------------
if st.button("Generate figure"):
    if not sequence:
        st.error("Please input sequence or upload FASTA")
    else:
        fig = plot(sequence, regions)

        st.pyplot(fig)

        buf_png = BytesIO()
        buf_svg = BytesIO()

        fig.savefig(buf_png, format="png", dpi=300, bbox_inches="tight")
        fig.savefig(buf_svg, format="svg", bbox_inches="tight")

        st.download_button("Download PNG", buf_png.getvalue(), "peptide.png")
        st.download_button("Download SVG", buf_svg.getvalue(), "peptide.svg")