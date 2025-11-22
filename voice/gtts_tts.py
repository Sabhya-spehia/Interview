"""
Text-to-speech using gTTS (Google Text-to-Speech).
Optional module for voice output.
"""

import os
from typing import Optional
from gtts import gTTS
import io


class GTTS_TTS:
    def __init__(self, language: str = "en", slow: bool = False):
        self.language = language
        self.slow = slow
    
    def synthesize(self, text: str, output_path: Optional[str] = None) -> Optional[bytes]:
        """
        Convert text to speech audio.
        
        Args:
            text: Text to convert to speech
            output_path: Optional path to save audio file
            
        Returns:
            Audio bytes or None if error
        """
        try:
            tts = gTTS(text=text, lang=self.language, slow=self.slow)
            
            if output_path:
                tts.save(output_path)
                return None
            else:
                # Return as bytes
                audio_buffer = io.BytesIO()
                tts.write_to_fp(audio_buffer)
                audio_buffer.seek(0)
                return audio_buffer.read()
        except Exception as e:
            print(f"Error in text-to-speech: {e}")
            return None
    
    def synthesize_to_file(self, text: str, output_path: str) -> bool:
        """
        Convert text to speech and save to file.
        
        Args:
            text: Text to convert
            output_path: Path to save audio file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            tts = gTTS(text=text, lang=self.language, slow=self.slow)
            tts.save(output_path)
            return True
        except Exception as e:
            print(f"Error in text-to-speech: {e}")
            return False

