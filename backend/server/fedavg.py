from __future__ import annotations

import numpy as np


def federated_average(client_updates: list[tuple[dict, int]]) -> dict:
    total_samples = sum(sample_count for _, sample_count in client_updates)
    if total_samples == 0:
        raise ValueError("No client samples available for aggregation.")

    weighted_coef = None
    weighted_intercept = None
    classes = None

    for params, sample_count in client_updates:
        weight = sample_count / total_samples
        coef = np.array(params["coef"], copy=True)
        intercept = np.array(params["intercept"], copy=True)
        classes = np.array(params["classes"], copy=True)

        if weighted_coef is None:
            weighted_coef = coef * weight
            weighted_intercept = intercept * weight
        else:
            weighted_coef += coef * weight
            weighted_intercept += intercept * weight

    return {
        "coef": weighted_coef,
        "intercept": weighted_intercept,
        "classes": classes,
    }
def fedavg(weights_list):
    if len(weights_list) == 0:
        return 0
    return sum(weights_list) / len(weights_list)