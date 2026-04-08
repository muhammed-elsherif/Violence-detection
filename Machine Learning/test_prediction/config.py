from together import Together
import os

# --- Parameters for violence detection ---
# FRAME_SIZE should match your model's expected input size (e.g., (224, 224))
# FRAME_SIZE = (64, 64)
FRAME_SIZE = (112, 112)
# FRAME_SIZE = (224, 224)
NUM_FRAMES = 16
# Toggle the flog `DONOT` comment it
YOLO_ENABLED = False
GUN_DETECTION_ENABLED = False
FIRE_DETECTION_ENABLED = False
SMOKE_DETECTION_ENABLED = False
OBJECT_DETECTION_ENABLED = False
FACE_DETECTION_ENABLED = False
CRASH_DETECTION_ENABLED = False
VIOLENCE_DETECTION_ENABLED = False
KNIFE_DETECTION_ENABLED = False
NLP_ENABLED = False

CONFIDENCE_THRESHOLD = 0.6
VIDEO_OUTPUT_DIR = 'output'

client = Together(api_key="50083608561d87385740404d639978a4fc68639b3f5da5fcd76f790f35b08203") # tgp_v1_IZOgwHGiasfDGBAKMQsczTl0AIhDQEmIl0IfKoEkc4E

API_URL = "http://127.0.0.1:8080/incorta/api/v2/demo/dashboards/b045f7c1-89a7-4e2d-a454-8c8adf28b11b/insights/6db704e6-2e52-4403-83b3-a8c91f9a15e7/query"
TOKEN = "+ui37sqitt4v4xUlr1pl9WcMdkVsz8K7+iQqQZi8SLsTOAIo/mE1xjkHvndMIfg4HK+utsCzZKN9sqQ6nUYd3jTfafopEmD8O/gOKQcbwF1kfIHZv0XNWcGQPFgVDwP9RCK9jqh5kf6OLbaOEclb4w=="

# Together API Configuration
TOGETHER_API_KEY = os.getenv("TOGETHER_API_KEY", "f565c78db8fb04705e787ceed5990cad79e48b47ad34b785c79e66a91fef4ae7")
