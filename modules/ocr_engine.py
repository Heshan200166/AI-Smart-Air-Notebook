import easyocr


class OCREngine:
    def __init__(self, languages=["en"]):
        self.reader = easyocr.Reader(languages, gpu=False)

    def read_image(self, image_path: str):
        results = self.reader.readtext(image_path)
        # results: list of (bbox, text, confidence)
        return results
