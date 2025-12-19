import re

class RubbishFilter:
    def __init__(self):
        self.rubbish_extensions = [
            '.png', '.jpg', '.jpeg', '.gif', '.css', '.js', '.ico', '.svg', '.woff',
            '.ttf', '.eot', '.mp3', '.mp4', '.avi', '.mov'
        ]
        self.rubbish_keywords = [
            'example.com', 'localhost', '127.0.0.1', 'test.com',
            'jquery', 'bootstrap', 'react', 'node_modules'
        ]

    def is_rubbish(self, text):
        text_lower = text.lower()
        # Check extensions
        if any(text_lower.endswith(ext) for ext in self.rubbish_extensions):
            return True
        # Check keywords
        if any(kw in text_lower for kw in self.rubbish_keywords):
            return True
        return False