# Pet Doll AI Assistant

## Overview

A Raspberry Pi 5-based interactive pet doll that combines AI conversation, computer vision, and voice interaction. The system creates a lifelike pet companion using Claude AI for intelligent conversation, camera-based object/face recognition, voice recognition for user input, and Korean female text-to-speech for responses. Designed specifically for Raspberry Pi 5 hardware with USB sound card and Camera Module 3.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Core Design Pattern
- **Modular Architecture**: Separates concerns into distinct modules (voice, vision, AI, TTS)
- **Async/Await Pattern**: Uses Python asyncio for non-blocking operations across all components
- **Event-Driven**: Main orchestrator coordinates between modules based on user interactions

### AI Integration
- **Claude AI Core**: Uses Anthropic's Claude models for conversation with Korean language personality
- **Model Flexibility**: Configurable model selection with fallback hierarchy (claude-3-5-sonnet → claude-3-sonnet → claude-3-haiku)
- **Vision Analysis**: Supports image analysis through Claude's vision capabilities
- **Personality System**: Custom system prompt defines friendly Korean pet doll character

### Voice Processing
- **Input**: Speech Recognition library with microphone input optimization for Raspberry Pi
- **Output**: Edge-TTS with Korean female voice (ko-KR-SunHiNeural)
- **Audio Handling**: Configurable energy thresholds and pause detection for reliable voice capture

### Computer Vision
- **OpenCV Integration**: Camera Module 3 support with 640x480 resolution at 30fps
- **Face Detection**: Haar cascade classifiers for face recognition
- **Object Detection**: Color-based detection system for basic object recognition
- **Vision-AI Bridge**: Camera captures converted to base64 for Claude AI analysis

### Hardware Optimization
- **Raspberry Pi 5 Specific**: Optimized camera and audio settings for Pi 5 hardware
- **USB Audio Support**: Compatible with USB sound cards for better audio quality
- **Graceful Degradation**: System continues operation even if hardware components fail (useful for development)

## External Dependencies

### AI Services
- **Anthropic Claude API**: Primary conversational AI service requiring ANTHROPIC_API_KEY
- **Edge-TTS**: Microsoft Edge text-to-speech service for Korean voice synthesis

### Hardware Libraries
- **OpenCV (opencv-python)**: Computer vision and camera handling
- **PyAudio**: Audio input/output for Raspberry Pi
- **SpeechRecognition**: Voice input processing

### Python Libraries
- **Anthropic**: Official Claude API client
- **NumPy**: Numerical operations for image processing
- **Pillow**: Image manipulation and processing

### Hardware Requirements
- Raspberry Pi 5
- Camera Module 3
- USB sound card
- Microphone input capability