# PhD committee talk: Beamer version with animations

Beamer deck in the **bt layout** (`beamerthemebt.sty` from the veto/combinatorial deck: Source Sans Pro, LuaLaTeX, `btframe`, blue UZH/SHiP footer, faded-chapter outline) with animations played by `\animategraphics`. Built from the interactive HTML deck in `../PhD_Committee_Presentation/`, which stays the live demo.

## Build
    latexmk main.tex        # LuaLaTeX via latexmkrc → main.pdf (about 15 MB, 37 pages)

On Overleaf set Menu → Compiler → LuaLaTeX.

- **Viewers:** the animations play in Adobe Acrobat/Reader, Okular and PDF-XChange (autoplay, loop).
  - Other viewers (macOS Preview, browsers) show the poster, which is the last frame of each animation.
  - Present from Acrobat.
- **`animate.sty`:** missing from the system TeX Live, so it is copied into `theme/` from CVMFS TeX Live 2025:
  `/cvmfs/sft.cern.ch/lcg/external/texlive/2025/texmf-dist/tex/latex/animate/`.

## Folder
| path | content | made by |
|---|---|---|
| `main.tex` | the deck, bt layout (6 chapters, 37 pages) | by hand |
| `beamerthemebt.sty`, `latexmkrc`, `fonts/`, `figs/logo_*.png` | bt layout, copied from bt_beamer | copied |
| `theme/` | `beamerthemeCERNship.sty`, `plotstyle.py`, logos, `animate.sty` | copied from the skill / CVMFS |
| `anim/<name>.pdf` | one animation = one multi-page PDF (one page per frame), tracked in git | `scripts/pack_anims.py` |
| `anim/<name>/f<i>.png` | frames, rendered 2400×920 (2× device pixels), saved 1600×613 palette PNG (96 colours), 6 fps; not tracked | `scripts/export_frames.py` | `scripts/export_frames.py` |
| `anim/ga/f<i>.png` | toy genetic algorithm, one frame per generation | `scripts/export_widgets.py` |
| `widgets/*.pdf` | CERN complex, signal diagrams, DOCA/IP, TRY cross-sections, loss curve, forced interactions, V0 disc, tag window | `scripts/export_widgets.py` (Chromium → SVG → Inkscape) |
| `plots/*.pdf` | bar charts (TRY 2026 rates, μ/ν inelastic, MS7 V0, combinatorial cut flow and pair types, veto designs) | `scripts/make_plots.py` |
| `figs/` | plots from the shield note and the veto deck (copies of `../PhD_Committee_Presentation/deck_figs`) | copied |

## Regenerate
    python3 scripts/export_frames.py [name ...]   # then: python3 scripts/pack_anims.py   # needs Chromium outside the sandbox; engine = ../PhD_Committee_Presentation/ship_explorer.html
    python3 scripts/export_widgets.py             # reads ../PhD_Committee_Presentation/committee_deck30.html
    python3 scripts/make_plots.py

- **Animations:** the frames come from the same event-display engine as the HTML deck:
  - TRY6 field map at y = 0, mean energy loss in iron;
  - cavern walls from MuonsAndMatter;
  - interaction products are illustrative.
- **Frame names** in `export_frames.py`: protons, sweep, low, mid, high, signal, mu_he, nu_he, kl, mu_cav, comb, dismu, cavmu, bounce, geo, cuda_mean, cuda_mcs.

## Numbers and normalisation
- **Shield:** rates per 5×10¹³ PoT, 2018 sample, as in the shield note (Conclusion, Analysis: secondaries at DSST1).
- **Veto and combinatorial:** per spill of 4×10¹³ PoT or per 15 years, from the veto deck (Presentation_Combinatorial/bt_beamer, sections 02–05). Z1′ results are preliminary.

## Log
- 2026-11-30: created.
  - Theme, frames exported (17 animations + GA), widgets exported, bar charts made, `main.tex` written and compiled.
  - Layout checked on a 75 dpi render of every page.
  - Remaining "Overfull vbox" on the Cuda Muons page: cosmetic, the page renders inside the frame.
- 2026-11-30: SND labels corrected (HGC + MGC in MS5, MTC in MS6) in the engine, the HTML decks and main.tex; `geo` and `cuda_*` frames re-exported.
- 2026-11-30: GA toy fixed: it stayed in the local minimum (initial population in a corner, shrinking mutation 0.12·0.85^g). Now mutation 0.30·0.9^g plus 4 random newcomers per generation, 20 generations. Toy check: 33/40 seeds reach the global minimum, median generation 8; the exported run ends on it.
- 2026-11-30: switched to the bt layout (user: use the bt_beamer layout, saved as default in memory and in the skill `cern-ship-slides/theme_bt`). Non-citation grey notes moved into the bullets, as the user prefers.
- 2026-11-30: main.pdf removed from git (57.6 MB > 50 MB limit of the GitHub/Overleaf sync); build it locally or on Overleaf.
- 2026-11-30: lighter deck: frames re-exported at 6 fps, 900 px, JPEG q72 (anim 64 → 16 MB, main.pdf 60 → 15 MB); main.pdf tracked again.
- 2026-11-30: fix: R1 signal lost 2.25 % was the 'without V0 rule' column; with the V0 rule (as the 60 ± 20 background) it is 3.86 % (veto deck 04_background_tagging.tex). Also in the HTML deck (and single-μ tagging 54 / 7 %).
- 2026-11-30: \anim counts the frames on disk at compile time (Overleaf failed with a stale main.tex asking for anim/comb/f27).
- 2026-11-30: Overleaf sync conflict: merged branch overleaf-2026-11-30-1004 keeping main (it only restored the old 12 fps frames, undid the R1 fix and deleted main.pdf). main.pdf untracked again: Overleaf builds it.
- 2026-11-30: Overleaf still failed (No PDF). Repo made self-contained: animate.sty copied to the root (no TEXINPUTS needed), main_cernship.tex and template.tex removed (the old CERNship version asked for 12 fps frames up to f53). main.tex is the only document.
- 2026-11-30: a second Overleaf merge (overleaf-2026-11-30-1015, 11:16) put back the old 12 fps main.tex with a mix of old and new frames (kl: 33 files, 66 asked). Restored the working tree of 414702d on top (new commit, no history rewrite).
- 2026-11-30: frames too blurry at 900 px JPEG: now rendered at 2× and saved as 1600 px palette PNG (anim 20 MB, PDF 19 MB). Slide 7: production table (μ and ν per spill by type, from the veto deck input slide). Slide 9: table of the main signal channels (veto deck signal slide). Background grids: label above each animation.
- 2026-11-30: Overleaf did not get all frame folders (frame counter gave -1). Each animation is now one multi-page PDF anim/<name>.pdf (\animategraphics{6}{anim/<name>}{}{} = all pages): 18 files instead of ~500, repo 81 files. Frame folders untracked.
- 2026-11-30: Overleaf loop: its project never took the GitHub version (every pull conflicted), so each sync pushed its stale snapshot back as 'Updates from Overleaf'. Merged overleaf-2026-11-30-1047 with -s ours, deleted the overleaf-* branches. Fix: new Overleaf project imported from GitHub.
- 2026-11-30: slide 4: CERN complex redrawn natively in TikZ (figs/cern_complex.tex): chain with energies, LHC + 4 experiments, TI2/TI8 in grey, SPS → TT20 → North Area → TCC8/ECN3 highlighted.
- 2026-11-30: new slides 'The SHiP mission' (portal table, SM ↔ hidden sector diagram, SND programme, timeline) and 'What SHiP can see' (Fig. 32 of the Annual Report 2026, figs/fip_sensitivity.png). Report info added: TRY choice at the Dec 2025 review (requirements slide), surrogate + pT-tail robustness, muon categories at the first station (Table 8), TDR dates. 39 pages.
- 2026-11-30: signal slide moved first in 'An event in SHiP'; selection slide: DOCA / vertex / IP / timing formulas (mathbox); momentum-classes slide: muon p–pT distribution back next to the energy-loss plot.
- 2026-11-30: new slide 'Tuned Return Yoke: diluted legs and layered legs' (robustness note Segmentation: sketch, f, X_inf, X±−X_inf, ratio to MS; dilution demonstrator plot x vs p_z; layered-map rates). 'Protons on target' animation → 'production' (protons + 30–300 GeV muon fan + forward neutrinos).
- 2026-11-30: selection slide: good-track sketch from the veto deck (bt_beamer figs/s12_sk1.pdf → figs/good_track_sketch.pdf) above the DOCA/IP sketch.
- 2026-11-30: 'TRY 2026 magnet by magnet' merged into the requirements slide (animation, bottom left). Cuda Muons: new slides 'how it works' (TikZ offline/online diagram + CPU/GPU figure + paper Fig. 3) and 'histograms and validation' (paper Figs. 2, 7); speed slide gets Fig. 8 (timing). Paper figures cropped from arXiv:2512.10520.

## 2026-11-30 — restructure after review (43 pages)
- Step 1: Cuda GPU-speed slide moved before "Requirements"; Cuda histograms → Back-up; loss function + GA merged; "Robustness" replaced by "Edge effect in MS7" (robustness note: σ/θ ∝ 1/(B√L), 30 cm corner cut 31.7 → 27.6 kHz).
- Step 2: selection reminder at the start; forced-interactions slide now has the framework-speed figure and numbers (3 220 spills, 2e7 MS7 interactions in 14 min, 72 s per design); MS7 row in mu_inel plot (1.4e13 interactions, 1.49e4 V0 decays left); K_L/V0 slide → Back-up; "Combinatorial pair types" removed; tagging slide rewritten (track and V0 sketches + windows); new GA-optimisation and Z1′ slides (veto deck).
- Summary replaced by the veto-deck conclusion (4 boxes) + muon-shield box; Back-up section at the end (Cuda validation, MS7 K_L, R1/R2/Z1′ bars).
- New figs: framework_speed, tag_track/v0_sketch, confusion_Z1p, ga_scheme, sketch_design.tex, ms7_edges, edge_cut_results.
- 2026-11-30: optimisation loop + loss/GA moved before "Requirements for a buildable shield" (method before the result).
- 2026-11-30: bar labels with more than 3 digits written as a×10^n (make_plots.sci); combinatorial tick ×4×10⁻¹⁰.
- 2026-11-30: Cuda GPU-speed slide: timing table rebuilt in LaTeX with ×10ⁿ (4.27×10⁶ s, 1.13×10⁴ s, 88.3 s), plot cropped from paper Fig. 8 (figs/cuda_fig8_plot.png). Other tables already use siunitx \num (×10ⁿ).
- 2026-11-30: cover title → "SHiP: a zero-background experiment".
- 2026-11-30: cover authors: + S. R. Qasim (UZH), L. F. Cattelan (UZH), M. Ferro-Luzzi (CERN), N. Serra (UZH).
