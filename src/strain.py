"""Two stationary peaks and independent Gaussian noise. No field data."""
import numpy as np


def simulate(c):
    x = np.arange(-150, 151, c['dx_m'])
    t = np.arange(0, 120 + c['dt_s'] / 2, c['dt_s'])
    d = c['peak_spacing_m'] / 2
    lobes = sum(np.exp(-0.5 * ((x - center) / c['lobe_sigma_m'])**2)
                for center in (-d, d))
    envelope = np.exp(-0.5 * ((t - c['center_s']) / 18)**2)
    clean = c['peak_nanostrain'] * np.outer(envelope, lobes)
    rng = np.random.default_rng(c['seed'])
    noisy = clean + rng.normal(0, c['noise_sd_nanostrain'], clean.shape)
    return x, t, clean, noisy


def average(a, center, n):
    if n < 1 or n % 2 == 0 or center < n // 2 or center + n // 2 >= len(a):
        raise ValueError('Use a positive odd window contained in the recording')
    return a[center - n//2:center + n//2 + 1].mean(axis=0)


def pick(x, profile):
    """Find the largest value on each side of zero. Supports batches."""
    indices = []
    for mask in (x < 0, x > 0):
        idx = np.flatnonzero(mask)
        indices.append(idx[np.argmax(profile[..., idx], axis=-1)])
    return tuple(indices)


def sensitivity(c, x, clean, center):
    # Use paired noise realizations so each window sees the same data.
    # Generate just the longest required interval, in bounded batches.
    rng = np.random.default_rng(c['seed'] + 1)
    max_n = max(c['windows'])
    errors = {n: [] for n in c['windows']}
    for first in range(0, c['trials'], 25):
        count = min(25, c['trials'] - first)
        noise = rng.normal(0, c['noise_sd_nanostrain'], (max_n, count, len(x)))
        for n in errors:
            profiles = average(clean, center, n) + average(noise, max_n // 2, n)
            left, right = pick(x, profiles)
            errors[n].extend(x[right] - x[left] - c['peak_spacing_m'])
    return {n: np.array(e) for n, e in errors.items()}
