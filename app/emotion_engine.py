from transformers import pipeline

emotion_model = pipeline(
    "text-classification",
    model="j-hartmann/emotion-english-distilroberta-base",
    top_k=1
)


def detect_emotion(text: str) -> str:

    if not text or not text.strip():
        return "neutral"

    try:

        result = emotion_model(text)

        label = result[0][0]["label"].lower()

        mapping = {
            "joy": "happy",
            "love": "affection",
            "sadness": "sad",
            "anger": "angry",
            "fear": "fear",
            "surprise": "surprised",
            "neutral": "neutral"
        }

        return mapping.get(label, label)

    except Exception as e:

        print("Emotion detection error:", e)

        return "neutral"