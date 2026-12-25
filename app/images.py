from dotenv import load_dotenv
from imagekitio import ImageKit
import os

load_dotenv() # Load environment variables from .env file

imagekit = ImageKit(
    private_key=os.environ.get('IMAGEKIT_PRIVATE_KEY'),
)

URL_ENDPOINT = os.environ.get('IMAGEKIT_URL_ENDPOINT')