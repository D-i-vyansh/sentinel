import os
import numpy as np
import cv2

# IMPORTANT: Setting the backend before importing keras
os.environ["KERAS_BACKEND"] = "tensorflow"
import keras
import tensorflow as tf

# 1. Keras 3 Mixed Precision (Model logs showed float16)
# Keras 3 handles this much more gracefully
keras.mixed_precision.set_global_policy("mixed_float16")

# 2. Define Custom Layer for Keras 3
@keras.utils.register_keras_serializable(package="Custom")
class SelfAttention(keras.layers.Layer):
    def __init__(self, num_heads=4, key_dim=64, **kwargs):
        super().__init__(**kwargs)
        self.num_heads = num_heads
        self.key_dim = key_dim
        # In Keras 3, we define sub-layers in __init__
        self.att = keras.layers.MultiHeadAttention(num_heads=num_heads, key_dim=key_dim)
        self.norm = keras.layers.LayerNormalization()

    def call(self, x):
        # Keras 3 handles dtypes automatically
        attn_output = self.att(x, x)
        return self.norm(x + attn_output)

    def get_config(self):
        config = super().get_config()
        config.update({
            "num_heads": self.num_heads,
            "key_dim": self.key_dim,
        })
        return config

# 3. Model Loading logic
MODEL_PATH = r"C:\Users\htc\Desktop\sentinel-ai\backend\models\best_model.keras"
model = None

print("\n" + "="*50)
print("🚀 SENTINEL AI: INITIALIZING KERAS 3 ENGINE")

if os.path.exists(MODEL_PATH):
    try:
        # Using standalone keras.models.load_model
        model = keras.models.load_model(
            MODEL_PATH,
            custom_objects={"SelfAttention": SelfAttention},
            compile=False
        )
        print("✅ SUCCESS: Model loaded via Keras 3 native loader.")
    except Exception as e:
        print(f"❌ LOAD ERROR: {str(e)}")
else:
    print(f"❌ FILE NOT FOUND: {MODEL_PATH}")
print("="*50 + "\n")

emotions = ["angry","contempt","disgust","fear","happy","neutral","sad","surprise"]

def predict_emotion(img):
    global model
    if model is None:
        return "Offline", 0.0
    
    try:
        # Preprocessing
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img_res = cv2.resize(img_rgb, (224, 224))
        
        # Keras 3 expects float32 inputs even for float16 models
        img_arr = img_res.astype("float32") / 255.0
        img_batch = np.expand_dims(img_arr, axis=0)

        # Run Prediction
        preds = model.predict(img_batch, verbose=0)
        
        # Process Results
        idx = np.argmax(preds[0])
        return emotions[idx], float(preds[0][idx])
    
    except Exception as e:
        print(f"⚠️ Prediction error: {e}")
        return "neutral", 0.0