# Run once on your computer: converts model.keras to a small weights.npz
import keras
import numpy as np

model = keras.models.load_model("model.keras")
data, acts = {}, []
for layer in model.layers:
    if layer.__class__.__name__ == "Dense":
        i = len(acts)
        data[f"w{i}"], data[f"b{i}"] = layer.get_weights()
        acts.append(layer.activation.__name__)
np.savez("weights.npz", acts=np.array(acts), **data)
print("Saved weights.npz with activations:", acts)
