from transformers import pipeline, AutoModelForSequenceClassification, AutoTokenizer
import torch
import numpy as np
import re

class TextDetector:
    def __init__(self, model_name: str = "Hello-SimpleAI/chatgpt-detector-roberta"):
        self.model_name = model_name
        self.pipeline = None

    def _load_model(self):
        if self.pipeline is None:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(self.model_name)
            self.pipeline = pipeline("text-classification", model=self.model, tokenizer=self.tokenizer)

    def detect(self, text: str):
        self._load_model()
        
        # Simple sentence splitter based on punctuation
        # This regex matches sentence endings while keeping them attached to the sentence
        sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]
        if not sentences:
            sentences = [text]

        sentence_analysis = []
        total_ai_score = 0
        total_human_score = 0

        for sent in sentences:
            inputs = self.tokenizer(sent, return_tensors="pt", truncation=True, max_length=512)
            with torch.no_grad():
                outputs = self.model(**inputs)
                probs = torch.nn.functional.softmax(outputs.logits, dim=-1)
                
            sent_human_score = probs[0][0].item() * 100
            sent_ai_score = probs[0][1].item() * 100
            
            label = "AI" if sent_ai_score > 50 else "Human"
            
            sentence_analysis.append({
                "text": sent,
                "ai_score": round(sent_ai_score, 2),
                "label": label
            })
            
            total_ai_score += sent_ai_score
            total_human_score += sent_human_score

        # Calculate overall percentages based on sentence averages
        avg_ai_score = total_ai_score / len(sentences) if sentences else 0
        avg_human_score = total_human_score / len(sentences) if sentences else 100

        # Backwards compatibility and explanation logic
        status = "Human"
        if avg_ai_score > 60:
            status = "AI"
        elif avg_ai_score > 30:
            status = "Mixed"
        else:
            status = "Human"

        is_ai = avg_ai_score > 50

        avg_ai_score_int = int(round(avg_ai_score))
        avg_human_score_int = 100 - avg_ai_score_int

        summary = (
            f"The analysis detects a {avg_ai_score_int}% AI influence. "
            + ("High uniformity suggests AI generation." if status == "AI" else 
               "Balanced patterns suggest a mix of human and AI content." if status == "Mixed" else 
               "Natural linguistic variations indicate human authorship.")
        )

        return {
            "ai_percentage": avg_ai_score_int,
            "human_percentage": avg_human_score_int,
            "chart_data": {
                "labels": ["AI Content", "Human Content"],
                "values": [avg_ai_score_int, avg_human_score_int]
            },
            "chart_config": {
                "type": "pie",
                "data": {
                    "labels": ["AI Content", "Human Content"],
                    "datasets": [
                        {
                            "data": [avg_ai_score_int, avg_human_score_int],
                            "backgroundColor": ["#ff4d4f", "#52c41a"]
                        }
                    ]
                }
            },
            "sentence_analysis": sentence_analysis,
            "summary": summary,
            # Keeping backwards compatibility fields
            "type": "text",
            "status": status,
            "is_ai_generated": is_ai,
            "ai_score": avg_ai_score_int,
            "human_score": avg_human_score_int,
            "confidence_score": max(avg_ai_score_int, avg_human_score_int),
            "explanation": summary,
            "model_used": self.model_name
        }

# Singleton instance
text_detector = TextDetector()
