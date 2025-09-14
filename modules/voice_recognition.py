"""
Voice Recognition module for pet doll
Uses speech recognition for capturing user voice input
"""

import asyncio
import logging
import speech_recognition as sr
from typing import Optional
import time

logger = logging.getLogger(__name__)

class VoiceRecognizer:
    """Voice recognition handler"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = None
        
        # Adjust for Raspberry Pi
        self.recognizer.energy_threshold = 300  # Minimum audio energy
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8  # Pause between words
        self.recognizer.phrase_threshold = 0.3  # Minimum phrase length
        
    async def initialize(self):
        """Initialize voice recognition system"""
        try:
            # Initialize microphone
            self.microphone = sr.Microphone()
            
            # Adjust for ambient noise
            logger.info("주변 소음을 측정하는 중... 잠시 조용히 해주세요.")
            if self.microphone:
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=2)
            
            logger.info("음성 인식 시스템 초기화 완료")
            
        except Exception as e:
            logger.warning(f"음성 인식 초기화 실패 (테스트 환경에서는 정상): {e}")
            # Don't raise exception - allow app to run without microphone for testing
            self.microphone = None
    
    async def listen(self, timeout: float = 5.0, phrase_time_limit: float = 5.0) -> Optional[str]:
        """
        Listen for voice input and convert to text
        
        Args:
            timeout: Maximum time to wait for speech
            phrase_time_limit: Maximum time for a single phrase
            
        Returns:
            Recognized text or None if no speech detected
        """
        try:
            # Check if microphone is available
            if not self.microphone:
                logger.info("마이크를 사용할 수 없습니다 (테스트 환경)")
                # Simulate user input for testing
                await asyncio.sleep(2)  # Prevent CPU spin
                return "안녕하세요"  # Mock input for testing
            
            logger.info("음성 입력을 기다리는 중...")
            
            # Listen for audio in a separate thread
            loop = asyncio.get_event_loop()
            audio = await loop.run_in_executor(
                None, 
                self._listen_for_audio,
                timeout,
                phrase_time_limit
            )
            
            if audio is None:
                return None
            
            # Recognize speech
            logger.info("음성을 텍스트로 변환하는 중...")
            text = await loop.run_in_executor(
                None,
                self._recognize_audio,
                audio
            )
            
            return text
            
        except Exception as e:
            logger.error(f"음성 인식 중 오류: {e}")
            return None
    
    def _listen_for_audio(self, timeout: float, phrase_time_limit: float):
        """
        Listen for audio input (blocking operation)
        
        Args:
            timeout: Maximum time to wait for speech
            phrase_time_limit: Maximum time for a single phrase
            
        Returns:
            Audio data or None
        """
        try:
            with self.microphone as source:
                # Listen for audio
                audio = self.recognizer.listen(
                    source, 
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )
                return audio
                
        except sr.WaitTimeoutError:
            logger.info("음성 입력 시간 초과")
            return None
        except Exception as e:
            logger.error(f"오디오 수집 실패: {e}")
            return None
    
    def _recognize_audio(self, audio):
        """
        Recognize speech from audio data (blocking operation)
        
        Args:
            audio: Audio data from microphone
            
        Returns:
            Recognized text or None
        """
        try:
            # Try Google Speech Recognition first (requires internet)
            text = self.recognizer.recognize_google(audio, language='ko-KR')
            logger.info(f"음성 인식 성공: {text}")
            return text
            
        except sr.UnknownValueError:
            logger.info("음성을 인식할 수 없습니다")
            return None
        except sr.RequestError as e:
            logger.error(f"음성 인식 서비스 오류: {e}")
            # Fallback to offline recognition if available
            try:
                # Try with alternative recognition engines
                # Note: This might not work without additional setup
                text = self.recognizer.recognize_sphinx(audio, language='ko-KR')
                logger.info(f"오프라인 음성 인식 성공: {text}")
                return text
            except:
                logger.error("오프라인 음성 인식도 실패했습니다")
                return None
        except Exception as e:
            logger.error(f"음성 인식 중 예외 발생: {e}")
            return None
    
    def adjust_sensitivity(self, energy_threshold: int = None, pause_threshold: float = None):
        """
        Adjust microphone sensitivity
        
        Args:
            energy_threshold: Minimum audio energy to consider as speech
            pause_threshold: Pause duration before considering speech ended
        """
        if energy_threshold is not None:
            self.recognizer.energy_threshold = energy_threshold
            logger.info(f"에너지 임계값 설정: {energy_threshold}")
        
        if pause_threshold is not None:
            self.recognizer.pause_threshold = pause_threshold
            logger.info(f"정지 임계값 설정: {pause_threshold}")
    
    async def calibrate(self):
        """Calibrate microphone for current environment"""
        try:
            logger.info("마이크를 조정하는 중... 잠시 조용히 해주세요.")
            loop = asyncio.get_event_loop()
            
            await loop.run_in_executor(
                None,
                self._calibrate_blocking
            )
            
            logger.info("마이크 조정 완료")
            
        except Exception as e:
            logger.error(f"마이크 조정 실패: {e}")
    
    def _calibrate_blocking(self):
        """Blocking calibration operation"""
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=3)