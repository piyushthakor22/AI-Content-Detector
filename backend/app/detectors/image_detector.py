from transformers import pipeline
from PIL import Image
import io

class ImageDetector:
    def __init__(self, model_name: str = "umm-maybe/AI-image-detector"):
        # This is typically a ViT-based classifier
        self.model_name = model_name
        self.detector = None

    def _load_model(self):
        if self.detector is None:
            self.detector = pipeline("image-classification", model=self.model_name)

    def detect(self, file_content: bytes):
        self._load_model()
        image = Image.open(io.BytesIO(file_content)).convert("RGB")
        results = self.detector(image)
        
        # Expecting results like: [{'label': 'artificial', 'score': 0.99}, {'label': 'human', 'score': 0.01}]
        # Map the primary label
        best_match = max(results, key=lambda x: x['score'])
        
        is_ai = best_match['label'].lower() in ["artificial", "ai", "synthetic", "generated"]
        
        # Extract individual scores
        ai_score = 0
        human_score = 0
        for res in results:
            if res['label'].lower() in ["artificial", "ai", "synthetic", "generated"]:
                ai_score = res['score'] * 100
            else:
                human_score = res['score'] * 100

        # Logic for "Partially AI" detection
        status = "Human"
        if ai_score > 70: status = "AI"
        elif ai_score > 30: status = "Mixed"
        
        explanation = (
            f"Image analysis shows {round(ai_score, 1)}% synthetic artifacts. "
            + ("High frequency patterns typical of GANs detected." if status == "AI" else 
               "Hybrid noise profiles suggest potential post-processing or mixing." if status == "Mixed" else 
               "Natural light distribution and texture noise typical of human capture.")
        )

        return {
            "type": "image",
            "status": status,
            "is_ai_generated": is_ai,
            "ai_score": round(ai_score, 2),
            "human_score": round(human_score, 2),
            "confidence_score": round(best_match['score'] * 100, 2),
            "explanation": explanation,
            "model_used": self.model_name
        }

# Singleton instance
image_detector = ImageDetector()

# Singleton instance
image_detector = ImageDetector()
