from deepface import DeepFace
import cv2

def detect_emotion(image_path):
    try:
        result = DeepFace.analyze(img_path=image_path, actions=['emotion'])
        emotion = result[0]['dominant_emotion']
        return emotion
    except Exception as e:
        print("Error detecting emotion:", e)
        return None
