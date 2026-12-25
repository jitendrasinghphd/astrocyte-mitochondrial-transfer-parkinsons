# Astrocytic mitochondria and neuronal recovery in Parkinson disease models

**Jitendra Singh, PhD, MBA** · First author of the underlying [iScience study](https://doi.org/10.1016/j.isci.2026.118138) · [Research profile](https://github.com/jitendrasinghphd)

In our study, we asked whether mitochondria from astrocytes could support injured neurons. We examined cellular stress and function in primary neurons, then measured tissue staining and behavior in a rat model. This follow-up asks a narrower question. **How far toward the control mean did each animal outcome move after mitochondrial delivery?**

[Open the notebook](walkthrough.ipynb) · [Download the dashboard](https://github.com/jitendrasinghphd/astrocyte-mitochondrial-transfer-parkinsons/raw/refs/heads/main/dashboard.html) · [Study data](study_data.csv) · [R verification](verify.R)

![The four approximate fractions of the lesion-to-control gap are 55% for TH staining, 77% for distance traveled, 89% for rearing and 75% for rotarod latency.](overview.png)

### Reading the result

In Figure 8C, the approximate rotarod means were **88 seconds** after lesion, **201 seconds** with mitochondrial delivery and **239 seconds** in controls. The treated mean fell about three quarters of the way from the lesion mean to the control mean. This figure describes the position of a group average. It cannot tell us how many animals improved.

The three motor readouts were closer to their respective control means than the TH staining readout on this scale. These outcomes measure different aspects of the model. A comparison of plotted means cannot establish that changes in TH staining caused changes in behavior.

## Study Data

The data here are **32 approximate group means digitized from six published panels**. The source is the cover-inclusive version of [Singh et al., iScience (2026)](https://doi.org/10.1016/j.isci.2026.118138). The study reports means with SEM. This analysis uses only the plotted means.

| Figure | Measurement | Study design |
| --- | --- | --- |
| 2B | Early apoptotic cells (%) | Primary neurons, 3 independent experiments |
| 2D | Calcium indicator fluorescence (Fluo-4 MFI) | Primary neurons, 3 independent experiments |
| 7B | Tyrosine hydroxylase (TH) immunoreactivity in the substantia nigra | 8 rats per group, 3–5 sections per brain |
| 8A–C | Distance traveled, rearing and rotarod latency on day 28 | 8 rats per group |

**Cellular comparisons.** In Figure 2B the early apoptotic fraction reads approximately 26% with mitochondria-depleted astrocyte-conditioned medium (md-ACM) and 9% after mitochondrial add-back. Figure 2D shows a lower calcium indicator signal with add-back in the same comparison. Compare each add-back only with its corresponding background. These groups are excluded from the animal comparison.

**Group labels.** In injured groups, labels after 6-OHDA name the added condition. Mito denotes astrocyte-derived mitochondria. In Figure 2, mdivi-1 refers to pretreated astrocytes. In Figures 7 and 8 it refers to mitochondria isolated from pretreated astrocytes. The animal comparison uses only control, lesion alone and lesion plus functional mitochondria.

## How the plots were read

1. Locate bars and horizontal mean lines on PDF pages 6, 13 and 14. The [reader](read_panels.py) searches small windows around manually located marks at four times the reference resolution. It uses the upper edge of each bar in Figures 2 and 7 and the middle of each mean line in Figure 8.
2. Save positions in [marks.csv](marks.csv). Coordinates are in reference pixels from the upper left, on an approximately 875 × 1,136 page. The zero and upper ticks anchor each linear scale. Convert a mark to its axis value with `maximum × (zero − y) / (zero − top)`.
3. Within each animal panel compute `100 × (Mito − Lesion) / (Control − Lesion)`. Zero corresponds to the lesion mean and 100 to the control mean. This descriptive comparison was added for the portfolio.
4. Move each of the three mean marks independently by ±1 reference pixel. The [range](comparison.csv) spans all eight combinations with axis ticks fixed. It reflects sensitivity to reading the plot. It excludes sampling error, axis calibration uncertainty and potential systematic errors from line thickness.

### Explore and reproduce

Download [dashboard.html](dashboard.html) and open it locally. Select a figure and change the mark tolerance from zero to three pixels. The dashboard works offline.

With Python 3.12 and R 4.5, run the following in the repository directory.

```bash
python -m pip install -r requirements.txt
python analysis.py
python -m pytest -q
Rscript verify.R
```

The [Python workflow](analysis.py) uses marks.csv to regenerate both output tables, the overview chart and the dashboard. The R script independently checks all 32 conversions and the four ratios and sensitivity ranges. To repeat the optional image-reading step, run `python read_panels.py article.pdf` with the cover-inclusive publisher PDF before running the analysis. Different PDF layouts require new coordinates.

### Scope and access

The findings concern experimental models. There are no individual measurements here, so this workflow cannot repeat the original statistical tests or estimate within-animal relationships. The source article directs requests for underlying data to its lead contact. No original laboratory files are included.

### Citation

Jitendra Singh, Virendra Tiwari, Alka Sharma and Shubha Shukla. [Astrocytic mitochondria restore neuronal bioenergetics and function in Parkinson disease models](https://doi.org/10.1016/j.isci.2026.118138). *iScience* 29, 118138 (2026).

Source article © 2026 The Authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Adaptations include digitized means, new calculations and visualizations. The AI-assisted portfolio code and dashboard were developed separately from the original publication.
