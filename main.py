#!/usr/bin/env python3
"""
Pet Doll AI Assistant for Raspberry Pi 5
애완 인형 AI 어시스턴트

This application creates an interactive pet doll using:
- Claude AI for conversation
- Camera for object and face recognition  
- Voice recognition for input
- Female voice synthesis for output

Designed specifically for Raspberry Pi 5 with USB sound card and camera module 3
"""

import asyncio
import logging
import os
import sys
from pathlib import Path

# Import our custom modules
from modules.voice_recognition import VoiceRecognizer
from modules.text_to_speech import TextToSpeech
from modules.camera_vision import CameraVision
from modules.claude_ai import ClaudeAI

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('pet_doll.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def load_env_from_dotenv() -> None:
    """Load environment variables from a local .env file if present.
    Uses python-dotenv when available, otherwise falls back to a minimal parser.
    """
    try:
        from dotenv import load_dotenv  # type: ignore
        env_path = Path(".env")
        if env_path.exists():
            load_dotenv(env_path)
            logger.info(".env 파일이 로드되었습니다 (python-dotenv 사용)")
        return
    except Exception:
        # Fallback to a very small manual parser
        env_path = Path(".env")
        if not env_path.exists():
            return
        try:
            with env_path.open("r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    if "=" not in line:
                        continue
                    key, value = line.split("=", 1)
                    key = key.strip()
                    # Remove optional surrounding quotes
                    value = value.strip().strip('"').strip("'")
                    # Do not overwrite pre-existing env vars
                    if key and key not in os.environ:
                        os.environ[key] = value
            logger.info(".env 파일이 로드되었습니다 (수동 파서 사용)")
        except Exception as e:
            logger.warning(f".env 로드 중 경고: {e}")

class PetDoll:
    """Main Pet Doll class that orchestrates all components"""
    
    def __init__(self):
        logger.info("애완 인형 시스템을 초기화하는 중...")
        
        # Initialize components
        self.voice_recognizer = VoiceRecognizer()
        self.tts = TextToSpeech()
        self.camera_vision = CameraVision()
        self.claude_ai = ClaudeAI()
        
        self.running = False
        self.test_mode = False  # Will be set based on hardware availability
        
    async def start(self):
        """Start the pet doll system"""
        logger.info("애완 인형이 시작됩니다!")
        
        # Initialize all components
        await self.tts.initialize()
        await self.voice_recognizer.initialize()
        await self.camera_vision.initialize()
        
        # Detect test mode (when both camera and microphone are unavailable)
        self.test_mode = (not hasattr(self.voice_recognizer, 'microphone') or 
                         self.voice_recognizer.microphone is None) and \
                        (not hasattr(self.camera_vision, 'camera') or 
                         self.camera_vision.camera is None)
        
        if self.test_mode:
            logger.info("테스트 모드 감지됨 - API 호출 중단")
        else:
            await self.claude_ai.initialize()
        
        # Say hello
        await self.tts.speak("안녕하세요! 저는 당신의 애완 인형이에요. 무엇이든 말씀해주세요!")
        
        self.running = True
        
        # Main interaction loop
        while self.running:
            try:
                await self.interaction_loop()
            except KeyboardInterrupt:
                logger.info("사용자가 시스템을 종료했습니다.")
                break
            except Exception as e:
                logger.error(f"오류가 발생했습니다: {e}")
                await self.tts.speak("죄송해요, 잠시 문제가 있었어요. 다시 말씀해주세요.")
                
        await self.shutdown()
    
    async def interaction_loop(self):
        """Main interaction loop"""
        logger.info("음성 입력을 기다리는 중...")
        
        # Listen for voice input
        user_speech = await self.voice_recognizer.listen()
        
        if user_speech:
            logger.info(f"사용자 음성: {user_speech}")
            
            # Check for exit commands
            if any(word in user_speech.lower() for word in ['종료', '끝', 'exit', 'quit', '그만']):
                await self.tts.speak("안녕히 계세요! 다음에 또 만나요!")
                self.running = False
                return
            
            # Capture current camera view
            image_data = await self.camera_vision.capture_and_analyze()
            
            # Get AI response
            if self.test_mode:
                # Use mock response in test mode to avoid API calls
                ai_response = self._get_mock_response(user_speech)
                logger.info(f"테스트 모드 응답: {ai_response}")
            else:
                ai_response = await self.claude_ai.get_response(
                    user_message=user_speech,
                    vision_data=image_data
                )
                logger.info(f"AI 응답: {ai_response}")
            
            if ai_response:
                # Speak the response
                await self.tts.speak(ai_response)
    
    def _get_mock_response(self, user_input: str) -> str:
        """Generate mock responses for testing without API calls"""
        mock_responses = [
            "테스트 환경에서 작동 중입니다. 실제 하드웨어에서는 더 자연스러운 대화가 가능해요!",
            "지금은 데모 모드예요. 라즈베리파이에서 실행하면 진짜 AI가 응답할거에요.",
            "테스트 중이니까 간단하게 응답할게요. 나중에 더 재미있는 대화 해요!",
            "하드웨어 연결 후에는 카메라로 보면서 대화할 수 있어요.",
            "지금은 연습 모드예요. 실제 환경에서 만나요!"
        ]
        
        # Simple response selection based on input length
        import hashlib
        hash_input = hashlib.md5(user_input.encode()).hexdigest()
        index = int(hash_input, 16) % len(mock_responses)
        return mock_responses[index]
    
    async def shutdown(self):
        """Cleanup and shutdown"""
        logger.info("애완 인형이 종료됩니다...")
        await self.camera_vision.cleanup()

async def main():
    """Main entry point"""
    try:
        # Load environment variables early (e.g., ANTHROPIC_API_KEY)
        load_env_from_dotenv()
        pet_doll = PetDoll()
        await pet_doll.start()
    except Exception as e:
        logger.error(f"시스템 시작 중 오류: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())