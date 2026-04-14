

import numpy as np

import cv2

from tensorflow.keras.models import load_model
print("🔥 model_service loaded")
import tensorflow as tf
from tensorflow.keras import mixed_precision

mixed_precision.set_global_policy('float32')

@tf.keras.utils.register_keras_serializable()
class SelfAttention(tf.keras.layers.Layer):
    def __init__(self, **kwargs):
        super(SelfAttention, self).__init__(**kwargs)
        self.att = tf.keras.layers.MultiHeadAttention(num_heads=4, key_dim=64)
        self.norm = tf.keras.layers.LayerNormalization()

    def call(self, x):
        # 🔥 FIX: ensure same dtype
        x = tf.cast(x, tf.float32)
        attn = self.att(x, x)
        attn = tf.cast(attn, tf.float32)
        return self.norm(x + attn)

try:
    print("📦 Loading model file...")
    model = load_model(
        "C:/Users/htc/Desktop/sentinel-ai/backend/models/best_model.keras",
        custom_objects={"SelfAttention": SelfAttention},
        compile=False,
        safe_mode=False 
    )
    print("✅ Model Loaded Successfully")

except Exception as e:
    print("❌ Model Loading Error:", e)
    model = None

emotions = ["angry","contempt","disgust","fear","happy","neutral","sad","surprise"]

def predict_emotion(img):
    if model is None:
        raise Exception("Model not loaded")
    img = cv2.resize(img, (224,224))
    img = img / 255.0
    img = np.reshape(img, (1,224,224,3))

    preds = model.predict(img, verbose=0)
    
    emotion = emotions[np.argmax(preds)]
    confidence = float(np.max(preds))

    return emotion, confidence