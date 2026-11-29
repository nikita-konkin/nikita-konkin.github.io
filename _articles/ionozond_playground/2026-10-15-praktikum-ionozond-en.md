---
title: "The ionozond Playground: Timing, Ionogram Cells and a Day on the Path, in Models You Can Move"
project: ionozond_playground
pair: ionozond-praktikum
platform: VK
type: Technical breakdown
date: 2026-10-15
source_rev: 9363fb38b5cec29f5d81923f929608a268963c93
lang: en
authors:
  - Nikita Konkin
summary: "Interactive models for a document on oblique chirp ionograms: start-time errors, FFT length and cell shape, the station schedule, the daily course and vertical sounding. A bilingual static site without libraries, the document's full text as a wiki, and Python checks of the models that found mistakes in the document itself."
translation_of: 2026-10-15-praktikum-ionozond.md
image: /assets/ionozond_playground/practicum-preview.png
links:
  repo: "https://github.com/nikita-konkin/ionozond-playground"
  demo: "https://konkin-nikita.ru/ionozond-playground/"
tags: [ionosphere, chirp-sounding, javascript, svg, visualisation, teaching]
---

The ionozond console comes with a document, "Oblique Chirp Ionograms": how a chirp ionogram forms, what its traces mean and where the picture can mislead. The document is detailed but static: a formula shows a relationship, not how it behaves at another frequency or another FFT length. The playground is five models for its parts, where the parameters move on sliders and the charts recompute at once.

The playground is a static site in Russian and English. No build, no server, no external libraries: plain scripts, with the charts drawn by hand in SVG. It opens with a double click on `index.html` or online — the site is published from the `main` branch through GitHub Actions, and the footer gives the published commit and its date.

## Timing and the schedule

Two pages take apart where the numbers on an ionogram come from.

- **chirptime errors.** Where the echo goes when the start time or the sweep rate is wrong: 1 ms of offset is 300 km of group path, 0.2 s is the edge of the unambiguous interval, and an error of an even number of seconds lands in the decimator's null.
- **The station schedule.** The ionozond planner step by step: the nearest start no sooner than 3 seconds ahead, stations skipped while the receiver is busy, and the conversion of `rep:offset` into chirptime.

## FFT length and the cell

An ionogram cell is k·N/f_IF in frequency by f_IF/(k·N) in delay, where k is the sweep rate and N the FFT length. Their product is always one, so the FFT length chooses not precision but a balance between frequency and delay. A new section opens one column at the "nose" of the 1F trace — where the lower and upper rays meet.

{% include screen.html src="/assets/ionozond_playground/cell-spectrum-en.webp" wide=true width=1413 height=755 caption="The spectrum of one column at the trace's nose: FFT bins, the continuous spectrum with a Hann window, and the rays' delays. Below, the working of the cell." alt="The spectrum of the column at 28.902 MHz over delay 9.05–9.40 ms and beat frequency −4540…−4700 Hz: three peaks — the X mode near 9.08 ms, the lower ray near 9.10 ms and the upper ray near 9.30 ms; a delay step of 4.88 µs; below the plot, Δf_b = 2.44 Hz, Δτ = 4.88 µs, Δf = 205 kHz and Δf·Δτ = 1" %}

The `check_cells.py` check repeats the section with full processing: a synthetic capture, the FFT, and the console's own small-object removal. The result is the same as on the page: at 500 kHz/s a 16,384-point FFT erases the trace, while 4,096 points keep it.

## A day on the path and vertical sounding

The "Day" page shows the MUF's daily course on the path. The model day is a schematic, and the page says so; a real day from the archive can be loaded instead, as JSON prepared by `tools/export_daily.py`.

{% include screen.html src="/assets/ionozond_playground/daily-muf-en.webp" wide=true width=962 height=1010 max=962 caption="A model day on the Cyprus–Yoshkar-Ola path: the MUF and the chosen operating frequency." alt="The daily MUF page: sliders for the operating frequency at 18.0 MHz, the time at 12:00, the night MUF at 12.0 MHz and the day MUF at 30.0 MHz; cards for the time, a MUF of 30.8 MHz, F/MUF 0.58 and 10.2 hours with mode 1F at F; a MUF curve from 7.5 to 35 MHz over 00:00–24:00 UTC with a horizontal line at the operating frequency" %}

The vertical ionosonde in the model repeats the station in the ionozond schedule: 50 kHz/s, 1–14 MHz. The same ionosphere is carried over to the oblique path by the secant law. The Python check agrees with the analytic formula for a single layer to within 0.02 km.

{% include screen.html src="/assets/ionozond_playground/vertical-sounding-en.webp" wide=true width=962 height=935 max=962 caption="A vertical ionogram for a daytime ionosphere of two parabolic layers." alt="The vertical sounding page: Day, Dusk and Night buttons, sliders for foF2 9.5 MHz, hmF2 290 km, F2 half-thickness 90 km and foE 2.8 MHz; a virtual-height ionogram from 0 to 800 km over 1–14 MHz with markers at foE 2.8 and foF2 9.5" %}

## The wiki and the glossary

The document's full text is in the playground as a wiki, in English and in Russian translation. The build script cuts the document into text blocks by their positions in the source, so markup and figures carry over unchanged, and the Russian version substitutes each block's translation. No block is left untranslated. Under each part are links to the models that illustrate it.

The glossary covers 16 terms: GDD, MUF and LUF, the trace, the 1F/2F/3F modes, O and X, foF2, chirp, FFT, IF, LO, SNR, chirptime, `rep:offset`, GPSDO and NTP. In the text of every page the first mention of a term is underlined with dots; hovering or tapping opens a short note with links to the document's part and the glossary.

The wiki turned out to have an unexpected role — checking the document itself. Work on the models found places that the document's own tables and formulas contradict. At first the playground corrected them at build time without touching the source: the spacing between modes and the choice of FFT length. Then the corrections moved into the document. The build stopped on them — the text to correct was no longer there — and the playground's patches were removed.

## Checking the models

Each model is checked independently by Python scripts in `tools/validate/`. The model day, the shape of the traces and the threshold in the cell section are schematics rather than measurements, and every page states it.

The theme switches with three buttons: match the system, light and dark. Every chart colour is a CSS variable, so switching needs no redraw.

## Conclusions

1. A model for a document is useful when its numbers are checked independently: the cell section is repeated with full processing, and the vertical ionogram's heights agree with the analytic formula.
2. Each model should state its limits: the model day and the shape of the traces are schematics, and the pages say so.
3. An interactive version of a document checks the document itself: work on the models found contradictions in the text, and the fixes went to the source.
4. A static site with no build and no libraries opens from disk and does not age along with dependencies.

## Availability

The source code and the model checks are open; the site works online and from disk.

- Playground: [konkin-nikita.ru/ionozond-playground](https://konkin-nikita.ru/ionozond-playground/)
- Source code: [github.com/nikita-konkin/ionozond-playground](https://github.com/nikita-konkin/ionozond-playground)
- Console and document: [github.com/nikita-konkin/ionozond](https://github.com/nikita-konkin/ionozond)
