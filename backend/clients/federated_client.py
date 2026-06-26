from __future__ import annotations

import numpy as np
from sklearn.linear_model import LogisticRegression

from backend.models.logistic_model import create_model, get_model_parameters, set_model_parameters

class FederatedClient:
    def __init__(self, device_name: str, X: np.ndarray, y: np.ndarray, classes: np.ndarray):
        self.device_name = device_name
        self.X = X
        self.y = y
        self.classes = classes
        self.model = create_model(num_classes=len(classes))
        self._bootstrap_model()

    def _bootstrap_model(self) -> None:
        # Ensure the client model owns the full class space before federated updates begin.
        unique_classes = np.unique(self.y)
        if len(unique_classes) == len(self.classes):
            self.model.fit(self.X, self.y)
            return

        synth_X = self.X[: len(self.classes)]
        synth_y = self.classes[: len(synth_X)]
        if len(synth_X) < len(self.classes):
            repeat_factor = int(np.ceil(len(self.classes) / max(1, len(synth_X))))
            synth_X = np.tile(synth_X, (repeat_factor, 1))[: len(self.classes)]
            synth_y = self.classes
        else:
            synth_y = self.classes
        self.model.fit(synth_X, synth_y)

    def train_round(self, global_parameters: dict) -> tuple[dict, int]:
        local_model = create_model(num_classes=len(self.classes))
        set_model_parameters(local_model, global_parameters)
        local_model.max_iter = 100
        local_model.warm_start = True
        local_model.fit(self.X, self.y)
        self.model = local_model
        return get_model_parameters(local_model), len(self.y)
