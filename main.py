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
        
    async def start(self):
        """Start the pet doll system"""
        logger.info("애완 인형이 시작됩니다!")
        
        # Initialize all components
        await self.tts.initialize()
        await self.voice_recognizer.initialize()
        await self.camera_vision.initialize()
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
            ai_response = await self.claude_ai.get_response(
                user_message=user_speech,
                vision_data=image_data
            )
            
            if ai_response:
                logger.info(f"AI 응답: {ai_response}")
                # Speak the response
                await self.tts.speak(ai_response)
    
    async def shutdown(self):
        """Cleanup and shutdown"""
        logger.info("애완 인형이 종료됩니다...")
        await self.camera_vision.cleanup()

async def main():
    """Main entry point"""
    try:
        pet_doll = PetDoll()
        await pet_doll.start()
    except Exception as e:
        logger.error(f"시스템 시작 중 오류: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())