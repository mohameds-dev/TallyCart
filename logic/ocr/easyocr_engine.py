import cv2
import easyocr


class EasyOCREngine:
    def __init__(self, gpu: bool = True):
        self._gpu = gpu

    def extract_text(self, image_path: str) -> str:
        image = self._load_image(image_path)

        config = {
            'greyscale': True,
            'clahe': {
                'clipLimit': 2.0,
                'tileGridSize': (8, 8),
            },
            'resize': {
                'max_width': 1200,
            },
        }

        processed_image_path = image_path.replace('.jpg', '_processed.jpg')
        image = self._preprocess_image(image, config)
        self._save_image(image, processed_image_path)

        extracted_lines = self._read_image_content(processed_image_path)
        return "\n".join(extracted_lines)

    def _load_image(self, image_path):
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Failed to load image from {image_path}")
        return image

    def _resize_image(self, image, max_width=1000):
        height, width = image.shape[:2]
        if width > max_width:
            scale_ratio = max_width / width
            image = cv2.resize(image, (max_width, int(height * scale_ratio)))
        return image

    def _preprocess_image(self, image, config={}):
        if config.get('resize'):
            max_width = config.get('resize').get('max_width')
            image = self._resize_image(image, max_width)

        if config.get('greyscale'):
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        if config.get('clahe'):
            clip_limit = config.get('clahe').get('clipLimit')
            tile_grid_size = config.get('clahe').get('tileGridSize')
            clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_grid_size)
            image = clahe.apply(image)

        return image

    def _save_image(self, image, path):
        cv2.imwrite(path, image)

    def _read_image_content(self, image_path):
        reader = easyocr.Reader(['en'], gpu=self._gpu)
        return reader.readtext(image_path, detail=0)
