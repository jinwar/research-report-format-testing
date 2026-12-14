# 115 · How accurately can we pick two strain peaks?

**Synthetic cross-well experiment** · [Review index](../README.md) · [Parameters](../config/115.json) · [Quarto source](115_strain.qmd)

**Using 21 samples at 60 s, we measured 116 m between peaks.** The true spacing is 120 m. Across 500 independent noise realizations, the mean absolute error was **3.28 m**.

## What does the fiber record?

Two stationary strain peaks, 120 m apart, grow and fade over two minutes. The signal is strongest at 60 s. We know the true centers, so we can measure the error introduced by noise and peak picking.

![Time increases downward. Two red lobes are centered near minus and plus 60 m.](figures/record.png)

**Figure 1.** The dashed line marks the selected time. Each pixel represents 2 m along the fiber and 0.5 s in time. The initial color limits are ±120 nanostrain. [Signal model](../src/strain.py) · [Figure code](../scripts/run_115.py) · [Inputs](../config/115.json)

## How do we estimate spacing?

For each position $x$, average $N=2h+1$ observations around time $t_0$. The benchmark uses $t_0=60$ s.

$$
\bar{\epsilon}_N(x) = \frac{1}{N}\sum_{j=-h}^{h}\epsilon(x,t_0+j\Delta t)
$$

Pick the largest value on each side of the midpoint. The distance between these picks estimates the spacing.

$$
\hat{d} = \underset{x>0}{\arg\max}\;\bar{\epsilon}_N(x) - \underset{x<0}{\arg\max}\;\bar{\epsilon}_N(x)
$$

![Strain along the fiber with picked maxima in orange and known centers marked by dashed lines.](figures/profile.png)

**Figure 2.** The picks fall at -56 m and +60 m. The signed spacing error is -4 m. The teal profile averages a 10 s span. Gray shows the original trace. [Figure code](../scripts/run_115.py) · [Profiles](../results/profiles.csv) · [Picks](../results/picks.csv)

**Try it yourself** · [Open the interactive report](115_strain.html) and select **Download raw file**. Open it in a browser and switch from 5 to 11 samples.

## Does averaging help across many trials?

At 60 s, each trial adds independent Gaussian noise with a standard deviation of 23 nanostrain to the same clean signal. Within a trial, all five windows use the same noise realization. This paired comparison isolates the effect of the window.

| Samples | Span (s) | Example spacing (m) | Mean absolute error (m) | 90th percentile (m) |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 114 | 7.48 | 16 |
| 5 | 2 | 120 | 4.70 | 10 |
| 11 | 5 | 130 | 3.68 | 8 |
| **21** | 10 | 116 | 3.28 | 6 |
| 41 | 20 | 118 | 2.83 | 6 |

The bold entry marks the selected window at the benchmark time of 60 s. Span measures the time from the first to the last sample. The last two columns summarize absolute spacing errors over 500 trials.

![Mean error falls as the window widens, while the 90th percentile levels off.](figures/sensitivity.png)

**Figure 3.** Orange rings mark the selected window. From 10 to 20 s the mean error drops by less than half a meter, while the 90th percentile stays at 6 m. [Figure code](../scripts/run_115.py) · [Summary table](../results/sensitivity.csv) · [All trials](../results/trials.csv)

## Interpretation and limits

**A single trace can be misleading.** Five samples recover exactly 120 m in this example. Eleven give 130 m, even though the mean error across trials decreases. At five samples, both picks shift 4 m to the left. Their errors cancel in the spacing.

**What averaging buys us.** Independent noise averages down as $1/\sqrt{N}$. The error in a peak location follows a different relationship because it depends on which channel wins the maximum.

**What remains uncertain.** These peaks stay fixed. A moving peak could smear across channels, and coherent noise could persist after averaging. The simulation tests a picker on two Gaussian lobes. It cannot establish a fracture distance or validate a field interpretation.

**Review question.** How fast would the peaks have to move before a 10 s window loses its advantage?

---

[Reproduce the analysis](../REPRODUCE.md) · [Numerical summary](../results/summary.json) · [Verification tests](../tests/test_strain.py)


