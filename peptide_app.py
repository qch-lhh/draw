import streamlit as st
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from io import BytesIO
import re


st.set_page_config(page_title="Peptide Coverage Plotter", layout="wide")

st.title("Peptide Coverage Plotter")
st.write("Paste protein sequence, choose red peptide regions, and generate a publication-style coverage map.")


def clean_sequence(text):
    return re.sub(r"[^A-Za-z]", "", text).upper()


def parse_regions(text):
    regions = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        line = line.replace(" ", "")
        if "-" not in line:
            st.warning(f"Invalid region: {line}")
            continue
        try:
            start, end = line.split("-", 1)
            start = int(start)
            end = int(end)
            if start > end:
                start, end = end, start
            regions.append((start, end, f"{start}-{end}"))
        except ValueError:
            st.warning(f"Invalid region: {line}")
    return regions


def find_peptides(sequence, peptide_text):
    regions = []
    for line in peptide_text.splitlines():
        peptide = clean_sequence(line)
        if not peptide:
            continue

        start = sequence.find(peptide)
        if start == -1:
            st.warning(f"Peptide not found: {peptide}")
        else:
            regions.append((start + 1, start + len(peptide), peptide))
    return regions


def draw_coverage(sequence, regions, cols, title, red_color, fontsize):
    rows = (len(sequence) + cols - 1) // cols
    fig_width = max(8, cols * 0.35)
    fig_height = max(2.5, rows * 0.55 + 1.4)

    fig, ax = plt.subplots(figsize=(fig_width, fig_height))

    for i, aa in enumerate(sequence):
        pos = i + 1
        row = i // cols
        col = i % cols
        y = rows - row - 1

        is_red = any(start <= pos <= end for start, end, _ in regions)

        if is_red:
            ax.add_patch(Rectangle((col, y), 1, 1, color=red_color))

        ax.add_patch(
            Rectangle(
                (col, y),
                1,
                1,
                fill=False,
                edgecolor="lightgray",
                linewidth=0.6,
            )
        )

        ax.text(
            col + 0.5,
            y + 0.5,
            aa,
            ha="center",
            va="center",
            fontsize=fontsize,
            color="black",
        )

    for x in range(1, cols + 1):
        if x == 1 or x % 5 == 0:
            ax.text(
                x - 0.5,
                -0.35,
                str(x),
                ha="center",
                va="center",
                fontsize=max(6, fontsize - 1),
            )

    ax.set_xlim(0, cols)
    ax.set_ylim(-0.9, rows)
    ax.axis("off")

    ax.text(
        cols / 2,
        -0.78,
        title,
        ha="center",
        va="center",
        fontsize=18,
        fontweight="bold",
    )

    plt.tight_layout()
    return fig


sequence_input = st.text_area(
    "Protein sequence",
    height=160,
    placeholder="Paste protein sequence here...",
)

sequence = clean_sequence(sequence_input)

mode = st.radio(
    "Choose red regions by:",
    ["Peptide sequences", "Start-end positions"],
    horizontal=True,
)

if mode == "Peptide sequences":
    peptide_input = st.text_area(
        "Peptide sequences, one per line",
        height=140,
        placeholder="SALTADGPFSVAT\nYTVSR\nLWVDNDTRY",
    )
    regions = find_peptides(sequence, peptide_input)

else:
    region_input = st.text_area(
        "Red regions, one per line, format: start-end",
        height=140,
        placeholder="1-5\n12-25\n40-56",
    )
    regions = parse_regions(region_input)


col1, col2, col3, col4 = st.columns(4)

with col1:
    cols = st.number_input("Amino acids per row", min_value=10, max_value=100, value=30)

with col2:
    title = st.text_input("Figure title", value="Peptide coverage")

with col3:
    fontsize = st.number_input("Letter font size", min_value=6, max_value=20, value=9)

with col4:
    red_color = st.color_picker("Highlight color", "#FF0000")


if st.button("Generate figure"):
    if not sequence:
        st.error("Please paste a protein sequence first.")
    else:
        fig = draw_coverage(sequence, regions, cols, title, red_color, fontsize)

        st.pyplot(fig)

        png_buffer = BytesIO()
        svg_buffer = BytesIO()

        fig.savefig(png_buffer, format="png", dpi=300, bbox_inches="tight")
        fig.savefig(svg_buffer, format="svg", bbox_inches="tight")

        st.download_button(
            label="Download PNG",
            data=png_buffer.getvalue(),
            file_name="peptide_coverage.png",
            mime="image/png",
        )

        st.download_button(
            label="Download SVG",
            data=svg_buffer.getvalue(),
            file_name="peptide_coverage.svg",
            mime="image/svg+xml",
        )
