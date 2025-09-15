"""
Text-to-Speech module using edge-tts for female voice
"""

import asyncio
import logging
import tempfile
import os
import subprocess
from typing import Optional
import edge_tts

logger = logging.getLogger(__name__)

class TextToSpeech:
    """Text-to-Speech handler using edge-tts with female Korean voice"""
    
    def __init__(self):
        # Use Korean female voice
        self.voice = "ko-KR-SunHiNeural"  # Korean female voice
        self.rate = "+0%"  # Normal speed
        self.volume = "+0%"  # Normal volume
        
    async def initialize(self):
        """Initialize TTS system"""
        try:
            # Test if we can create a voice
            await self._test_voice()
            logger.info("TTS 시스템 초기화 완료")
        except Exception as e:
            logger.error(f"TTS 초기화 실패: {e}")
            raise
    
    async def _test_voice(self):
        """Test voice synthesis"""
        try:
            communicate = edge_tts.Communicate("테스트", self.voice)
            with tempfile.NamedTemporaryFile(delete=True, suffix=".wav") as tmp_file:
                await communicate.save(tmp_file.name)
            logger.info("음성 합성 테스트 성공")
        except Exception as e:
            logger.error(f"음성 합성 테스트 실패: {e}")
            raise
    
    async def speak(self, text: str):
        """
        Convert text to speech and play it
        
        Args:
            text: Text to speak
        """
        if not text or not text.strip():
            return
            
        try:
            logger.info(f"음성 출력: {text}")
            
            # Create temporary file for audio
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
                tmp_path = tmp_file.name
            
            try:
                # Generate speech
                communicate = edge_tts.Communicate(
                    text, 
                    self.voice,
                    rate=self.rate,
                    volume=self.volume
                )
                await communicate.save(tmp_path)
                
                # Play audio using system command
                # For Raspberry Pi, we'll use aplay (ALSA audio player)
                await self._play_audio(tmp_path)
                
            finally:
                # Clean up temporary file
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass
                    
        except Exception as e:
            logger.error(f"음성 출력 실패: {e}")
    
    async def _play_audio(self, audio_file: str):
        """
        Play audio file using system audio player
        
        Args:
            audio_file: Path to audio file
        """
        try:
            # Try different audio players in order of preference
            # Allow overriding audio player and device via environment variables
            preferred_player = os.environ.get("AUDIO_PLAYER", "aplay").strip()
            alsa_device = os.environ.get("AUDIO_DEVICE", "plughw:0,0").strip()

            players = []
            if preferred_player == "aplay":
                players.append(["aplay", "-q", "-D", alsa_device, audio_file])
                players.append(["aplay", "-q", audio_file])  # fallback without explicit device
            elif preferred_player == "paplay":
                players.append(["paplay", audio_file])
            else:
                # Unknown player specified; try common players
                players.append(["aplay", "-q", "-D", alsa_device, audio_file])
                players.append(["aplay", "-q", audio_file])

            # Additional generic fallbacks
            players.append(["paplay", audio_file])  # PulseAudio player
            players.append(["ffplay", "-nodisp", "-autoexit", audio_file])  # FFmpeg player
            players.append(["mpg123", audio_file])  # MPG123 player
            
            for player_cmd in players:
                try:
                    process = await asyncio.create_subprocess_exec(
                        *player_cmd,
                        stdout=asyncio.subprocess.DEVNULL,
                        stderr=asyncio.subprocess.DEVNULL
                    )
                    await process.wait()
                    
                    if process.returncode == 0:
                        logger.debug(f"음성 재생 성공: {player_cmd[0]}")
                        return
                    else:
                        logger.debug(f"음성 재생 실패: {player_cmd[0]}")
                        
                except FileNotFoundError:
                    logger.debug(f"오디오 플레이어를 찾을 수 없음: {player_cmd[0]}")
                    continue
                except Exception as e:
                    logger.debug(f"오디오 재생 오류 ({player_cmd[0]}): {e}")
                    continue
            
            logger.error("사용 가능한 오디오 플레이어를 찾을 수 없습니다")
            
        except Exception as e:
            logger.error(f"오디오 재생 중 오류: {e}")
    
    def set_voice_settings(self, voice: Optional[str] = None, rate: Optional[str] = None, volume: Optional[str] = None):
        """
        Update voice settings
        
        Args:
            voice: Voice name (e.g., "ko-KR-SunHiNeural")
            rate: Speech rate (e.g., "+0%", "+50%", "-50%")
            volume: Volume (e.g., "+0%", "+50%", "-50%")
        """
        if voice:
            self.voice = voice
        if rate:
            self.rate = rate
        if volume:
            self.volume = volume
            
        logger.info(f"음성 설정 업데이트: voice={self.voice}, rate={self.rate}, volume={self.volume}")