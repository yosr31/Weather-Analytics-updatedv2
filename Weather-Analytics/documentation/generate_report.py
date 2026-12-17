"""Run real benchmarks and write a styled Markdown/PDF performance report."""
import html
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from benchmark_runner import benchmark

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

D = ROOT / "documentation"
SMALL = ROOT / "datasets" / "validated_weather.csv"
BIG = ROOT / "results" / "large.csv"
NAVY = colors.HexColor("#14283F")
INK = colors.HexColor("#24364B")
MUTED = colors.HexColor("#66788A")
PALE = colors.HexColor("#F2F6FA")
LINE = colors.HexColor("#DCE5EE")
WHITE = colors.white


def version(command):
    result = subprocess.run(
        [command, "--version"], capture_output=True, text=True, check=True
    )
    return result.stdout.splitlines()[0]


def create_chart(result, dataset, label):
    colors_by_language = {"Java": "#3478D4", "C": "#16A085"}
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
    fig.patch.set_facecolor("white")

    for ax in axes:
        ax.set_facecolor("#F5F8FB")
        ax.grid(axis="y", color="#DCE5EE", linewidth=0.8)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#C9D5E0")
        ax.spines["bottom"].set_color("#C9D5E0")
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))

    for language, color in colors_by_language.items():
        language_runs = [run for run in result["runs"] if run["language"] == language]
        sequential = next(run for run in language_runs if run["mode"] == "Sequential")
        parallel = sorted(
            (run for run in language_runs if run["mode"] == "Multithreaded"),
            key=lambda run: run["threads"],
        )
        threads = [1] + [run["threads"] for run in parallel]
        times = [sequential["time_ns"] / 1e6] + [
            run["time_ns"] / 1e6 for run in parallel
        ]
        speedups = [1] + [run["speedup"] for run in parallel]
        axes[0].plot(
            threads, times, marker="o", linewidth=2.4, markersize=6,
            color=color, label=language,
        )
        axes[1].plot(
            threads, speedups, marker="o", linewidth=2.4, markersize=6,
            color=color, label=language,
        )

    axes[0].set_title("Runtime", loc="left", color="#24364B", fontweight="bold")
    axes[0].set_ylabel("Median elapsed time (ms)")
    axes[0].set_xlabel("Worker threads (1 = sequential)")
    axes[1].set_title("Relative performance", loc="left", color="#24364B", fontweight="bold")
    axes[1].set_ylabel("Speedup vs. sequential")
    axes[1].set_xlabel("Worker threads")
    axes[1].axhline(1, color="#8998A8", linewidth=1, linestyle="--")
    for ax in axes:
        ax.legend(frameon=False, loc="best")
        ax.margins(x=0.12, y=0.18)
    fig.suptitle(label, x=0.02, y=1.04, ha="left", color="#66788A", fontsize=10)
    fig.tight_layout()
    name = f"graph_{dataset.stem}.png"
    fig.savefig(D / name, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return name


def markdown_table(rows):
    header = ["Language", "Threads", "Time (ms)", "Speedup", "Efficiency", "Amdahl limit"]
    lines = ["|" + "|".join(header) + "|", "|" + "|".join(["---"] * len(header)) + "|"]
    for run in rows:
        parallel = run["mode"] == "Multithreaded"
        lines.append(
            "|"
            + "|".join(
                [
                    run["language"],
                    str(run["threads"]) if parallel else "seq",
                    f'{run["time_ns"] / 1e6:.2f}',
                    f'{run["speedup"]:.2f}' if parallel else "1.00",
                    f'{run["efficiency_pct"]:.0f}%' if parallel else "-",
                    f'{run["amdahl_theoretical_speedup"]:.2f}' if parallel else "-",
                ]
            )
            + "|"
        )
    return "\n".join(lines)


def pdf_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            "Hero", parent=styles["Title"], fontName="Helvetica-Bold",
            fontSize=23, leading=27, textColor=WHITE, alignment=TA_LEFT,
        )
    )
    styles.add(
        ParagraphStyle(
            "HeroMeta", parent=styles["Normal"], fontSize=9, leading=14,
            textColor=colors.HexColor("#C4D7EA"), alignment=TA_RIGHT,
        )
    )
    styles.add(
        ParagraphStyle(
            "Section", parent=styles["Heading2"], fontName="Helvetica-Bold",
            fontSize=15, leading=19, textColor=NAVY, spaceBefore=11, spaceAfter=7,
        )
    )
    styles.add(
        ParagraphStyle(
            "BodyReport", parent=styles["BodyText"], fontSize=9, leading=14,
            textColor=INK, spaceAfter=6,
        )
    )
    styles.add(
        ParagraphStyle(
            "CardLabel", parent=styles["Normal"], fontSize=7, leading=9,
            textColor=MUTED,
        )
    )
    styles.add(
        ParagraphStyle(
            "CardValue", parent=styles["Normal"], fontName="Helvetica-Bold",
            fontSize=13, leading=16, textColor=NAVY,
        )
    )
    styles.add(
        ParagraphStyle(
            "SmallNote", parent=styles["BodyText"], fontSize=8, leading=12,
            textColor=MUTED, spaceBefore=4, spaceAfter=7,
        )
    )
    return styles


def pdf_card(label, value, width, styles):
    card = Table(
        [[Paragraph(label.upper(), styles["CardLabel"])],
         [Paragraph(value, styles["CardValue"])]],
        colWidths=[width],
    )
    card.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PALE),
                ("BOX", (0, 0), (-1, -1), 0.6, LINE),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, 0), 9),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 3),
                ("TOPPADDING", (0, 1), (-1, 1), 2),
                ("BOTTOMPADDING", (0, 1), (-1, 1), 10),
            ]
        )
    )
    return card


def add_page_chrome(canvas, doc):
    canvas.saveState()
    page_width, page_height = landscape(A4)
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.6)
    canvas.line(20 * mm, 15 * mm, page_width - 20 * mm, 15 * mm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(20 * mm, 10 * mm, "WEATHER ANALYTICS  /  PERFORMANCE")
    canvas.drawRightString(page_width - 20 * mm, 10 * mm, f"{doc.page}")
    canvas.restoreState()


def main():
    head, *rows = SMALL.read_text(encoding="utf-8").splitlines()
    BIG.write_text("\n".join([head] + rows * 25) + "\n", encoding="utf-8")
    cpu_count = __import__("os").cpu_count()
    environment = (
        f"{platform.platform()}; logical CPUs: {cpu_count}; "
        f"{version('java')}; {version('gcc')} (-O2)."
    )
    reports = []
    try:
        for dataset, label in [
            (SMALL, f"{len(rows):,} rows"),
            (BIG, f"{len(rows) * 25:,} rows (sample repeated 25 times)"),
        ]:
            result = benchmark(dataset, (2, 4, 8), 5)
            runs = result["runs"]
            parallel = [run for run in runs if run["mode"] == "Multithreaded"]
            best = max(parallel, key=lambda run: run["speedup"])
            serial_fractions = {
                run["language"]: run["amdahl_serial_fraction_estimate"]
                for run in parallel
            }
            graph = create_chart(result, dataset, label)
            reports.append(
                {
                    "result": result,
                    "label": label,
                    "graph": graph,
                    "best": best,
                    "serial_fractions": serial_fractions,
                    "rows": runs,
                }
            )
    finally:
        if BIG.exists():
            BIG.unlink()

    generated_at = reports[0]["result"]["created_at"]
    markdown = [
        "# Weather Analytics | Performance Report",
        f"> Generated {generated_at} · {environment}",
        "",
        "## At a glance",
    ]
    for report in reports:
        best = report["best"]
        markdown.append(
            f"- **{report['label']}:** best observed speedup "
            f"**{best['speedup']:.2f}×** ({best['language']}, {best['threads']} threads); "
            f"correctness **{report['result']['correctness']}**."
        )
    markdown.extend(
        [
            "",
            "## Methodology",
            "Each program parses the same CSV and computes count, sums, minimum, maximum, "
            "hot and rainy counts using integers scaled by 1000. Rows are split into "
            "contiguous ranges, one per thread. Each thread writes only its private "
            "accumulator; the main thread merges them after joining, so no locks are "
            "needed. Times are medians of 5 runs, measured inside each program (JVM "
            "startup excluded, file reading included). The parallel versions load all "
            "rows into memory first, while the sequential versions stream them, so "
            "their memory behaviour differs.",
            "",
            "## Test environment",
            html.escape(environment),
        ]
    )
    if cpu_count is not None and cpu_count < 2:
        markdown.extend(
            [
                "",
                "> **Limitation:** only one logical CPU was available, so threads could "
                "not run in parallel. These timings show threading overhead, not "
                "multicore scaling. Rerun this script on a multicore computer.",
            ]
        )

    for report in reports:
        result = report["result"]
        best = report["best"]
        fractions = report["serial_fractions"]
        markdown.extend(
            [
                "",
                f"## Results: {report['label']}",
                markdown_table(report["rows"]),
                "",
                f"![Runtime and speedup for {report['label']}]({report['graph']})",
                "",
                "Measured serial (file reading) fraction f: "
                + ", ".join(f"{lang} {fraction:.2f}" for lang, fraction in fractions.items())
                + ". Limit S(n) = 1 / (f + (1 - f) / n). It assumes n available cores "
                "and ignores thread overhead; merging is counted as parallel, which is "
                "slightly optimistic.",
                "",
                f"**Correctness:** {result['correctness']} (all Java and C outputs "
                f"identical). **Best measured speedup:** {best['speedup']:.2f}× "
                f"({best['language']}, {best['threads']} threads).",
            ]
        )

    overall_best = max((report["best"] for report in reports), key=lambda run: run["speedup"])
    markdown.extend(
        [
            "",
            "## Conclusions",
            "All implementations agree. Reading the file is serial and limits the "
            "achievable speedup, so parallel reading or parsing in chunks is the next "
            "improvement. Judge scaling only from runs on a machine with at least as "
            f"many cores as threads. The strongest result in this run was "
            f"**{overall_best['speedup']:.2f}×** ({overall_best['language']}, "
            f"{overall_best['threads']} threads).",
        ]
    )
    (D / "REPORT.md").write_text("\n\n".join(markdown) + "\n", encoding="utf-8")

    styles = pdf_styles()
    page_width, _ = landscape(A4)
    content_width = page_width - 40 * mm
    doc = SimpleDocTemplate(
        str(D / "REPORT.pdf"),
        pagesize=landscape(A4),
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=17 * mm,
        bottomMargin=20 * mm,
        title="Weather Analytics Performance Report",
        author="Weather Analytics",
    )
    story = []
    hero = Table(
        [[
            Paragraph(
                "Weather Analytics<br/><font size='12'>Performance Report</font>",
                styles["Hero"],
            ),
            Paragraph(
                f"<b>BENCHMARK EDITION</b><br/>{generated_at}",
                styles["HeroMeta"],
            ),
        ]],
        colWidths=[content_width * 0.69, content_width * 0.31],
    )
    hero.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), NAVY),
                ("BOX", (0, 0), (-1, -1), 0, NAVY),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (0, 0), 17),
                ("RIGHTPADDING", (0, 0), (0, 0), 12),
                ("LEFTPADDING", (1, 0), (1, 0), 8),
                ("RIGHTPADDING", (1, 0), (1, 0), 17),
                ("TOPPADDING", (0, 0), (-1, -1), 16),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 16),
            ]
        )
    )
    story.extend([hero, Spacer(1, 8 * mm)])
    story.append(Paragraph("Benchmark snapshot", styles["Section"]))
    story.append(Paragraph(html.escape(environment), styles["BodyReport"]))

    card_width = (content_width - 18) / 4
    for report in reports:
        result = report["result"]
        best = report["best"]
        row_count = result["runs"][0]["stats"]["count"]
        story.append(Paragraph(f"Results  /  {report['label']}", styles["Section"]))
        cards = [
            pdf_card("Validated rows", f"{row_count:,}", card_width, styles),
            pdf_card("Samples per configuration", str(result["repeats"]), card_width, styles),
            pdf_card("Best speedup", f"{best['speedup']:.2f}×", card_width, styles),
            pdf_card("Best configuration", f"{best['language']} · {best['threads']} threads", card_width, styles),
        ]
        summary = Table([cards], colWidths=[card_width] * 4)
        summary.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("LEFTPADDING", (-1, 0), (-1, 0), 0),
                    ("RIGHTPADDING", (-1, 0), (-1, 0), 0),
                ]
            )
        )
        story.extend([summary, Spacer(1, 5 * mm)])

        table_data = [
            ["Language", "Threads", "Time (ms)", "Speedup", "Efficiency", "Amdahl limit"]
        ]
        for run in report["rows"]:
            parallel = run["mode"] == "Multithreaded"
            table_data.append(
                [
                    run["language"],
                    str(run["threads"]) if parallel else "seq",
                    f'{run["time_ns"] / 1e6:.2f}',
                    f'{run["speedup"]:.2f}' if parallel else "1.00",
                    f'{run["efficiency_pct"]:.0f}%' if parallel else "—",
                    f'{run["amdahl_theoretical_speedup"]:.2f}' if parallel else "—",
                ]
            )
        results_table = Table(
            table_data,
            colWidths=[
                content_width * 0.19,
                content_width * 0.13,
                content_width * 0.17,
                content_width * 0.17,
                content_width * 0.17,
                content_width * 0.17,
            ],
            repeatRows=1,
        )
        results_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("TEXTCOLOR", (0, 1), (-1, -1), INK),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PALE]),
                    ("LINEBELOW", (0, 0), (-1, 0), 0.8, NAVY),
                    ("LINEBELOW", (0, 1), (-1, -1), 0.4, LINE),
                    ("ALIGN", (1, 0), (-1, -1), "CENTER"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                    ("TOPPADDING", (0, 0), (-1, -1), 7),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ]
            )
        )
        story.extend([results_table, Spacer(1, 4 * mm)])
        story.append(
            Image(str(D / report["graph"]), width=content_width, height=content_width / 3.05)
        )
        fractions = ", ".join(
            f"{language} {fraction:.2f}"
            for language, fraction in report["serial_fractions"].items()
        )
        note = (
            f"<b>Correctness: {result['correctness']}.</b> All Java and C outputs "
            f"matched. Measured serial file-reading fraction: {html.escape(fractions)}. "
            "Amdahl limit assumes the requested number of available cores and ignores "
            "thread overhead, so it is an optimistic upper bound."
        )
        story.append(Paragraph(note, styles["SmallNote"]))

    if cpu_count is not None and cpu_count < 2:
        story.append(Paragraph("Environment limitation", styles["Section"]))
        story.append(
            Paragraph(
                "Only one logical CPU was available, so threads could not execute in "
                "parallel. These measurements show threading overhead rather than "
                "multicore scaling; rerun on a multicore machine for a scaling comparison.",
                styles["BodyReport"],
            )
        )
    story.append(Paragraph("Conclusion", styles["Section"]))
    story.append(
        Paragraph(
            "All implementations agree. File reading is serial and limits the achievable "
            "speedup, making parallel reading or chunked parsing the next improvement. "
            "Judge scaling only on a machine with at least as many available cores as "
            f"threads. The strongest observed result was {overall_best['speedup']:.2f}× "
            f"with {overall_best['language']} at {overall_best['threads']} threads.",
            styles["BodyReport"],
        )
    )
    doc.build(story, onFirstPage=add_page_chrome, onLaterPages=add_page_chrome)


if __name__ == "__main__":
    main()
