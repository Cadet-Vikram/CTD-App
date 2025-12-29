import io
import torch
import numpy as np
from PIL import Image
from facenet_pytorch import MTCNN, InceptionResnetV1
from sqlalchemy.orm import Session
from app.db import models
from typing import List, Tuple

# Global models to load once
mtcnn = None
resnet = None

def load_models():
    global mtcnn, resnet
    if mtcnn is None:
        mtcnn = MTCNN(keep_all=False, device='cpu') # Use CPU for MVP/Server compatibility
    if resnet is None:
        resnet = InceptionResnetV1(pretrained='vggface2').eval()

def get_embedding(image_bytes: bytes) -> List[float]:
    """
    Generate embedding from image bytes.
    Returns None if no face detected.
    """
    load_models()
    try:
        img = Image.open(io.BytesIO(image_bytes))
        # Convert to RGB if not
        if img.mode != 'RGB':
            img = img.convert('RGB')
            
        # Get cropped face
        img_cropped = mtcnn(img)
        
        if img_cropped is None:
            return None # No face detected
            
        # Get embedding
        with torch.no_grad():
            embedding = resnet(img_cropped.unsqueeze(0))
            
        return embedding[0].numpy().tolist()
    except Exception as e:
        print(f"Error in AI processing: {e}")
        return None

def find_matches(target_embedding: List[float], db: Session, threshold: float = 0.6) -> List[models.Report]:
    """
    Find matching reports from the database.
    Simple linear search for MVP. PROD: Use vector DB (pgvector/milvus).
    """
    if not target_embedding:
        return []
        
    reports = db.query(models.Report).filter(models.Report.embedding.isnot(None)).all()
    matches = []
    
    target_vec = np.array(target_embedding)
    
    for report in reports:
        if not report.embedding:
            continue
            
        try:
            # Parse embedding (stored as string/JSON in MVP)
            # Assuming stored as simple string "0.1,0.2,..." or similar
            # Since we haven't defined storage format, let's assume JSON list string
            import json
            db_vec = np.array(json.loads(report.embedding))
            
            # OpenAI uses cosine similarity, FaceNet often uses L2 (Euclidean).
            # FaceNet pretrained on vggface2: Euclidean distance < ~1.0 is match (varies).
            # For normalized vectors, cosine distance is related.
            # Let's use Euclidean distance.
            dist = np.linalg.norm(target_vec - db_vec)
            
            # Threshold: Lower is better match. 
            # 0.6 is a conservative threshold for FaceNet (safe). 1.0 is loose.
            if dist < threshold:
                matches.append(report)
                
        except Exception as e:
            print(f"Error matching report {report.id}: {e}")
            continue
            
    return matches
