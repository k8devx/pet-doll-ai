"""
Claude AI module for pet doll conversation
"""

import os
import sys
import logging
import anthropic
from anthropic import Anthropic
import base64
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class ClaudeAI:
    """Claude AI handler for conversation and vision analysis"""
    
    def __init__(self):
        # The newest Anthropic model is "claude-sonnet-4-20250514", not "claude-3-7-sonnet-20250219", "claude-3-5-sonnet-20241022" nor "claude-3-sonnet-20240229". 
        # If the user doesn't specify a model, always prefer using "claude-sonnet-4-20250514" as it is the latest model.
        # Make model configurable with fallback for compatibility
        self.model = os.environ.get('ANTHROPIC_MODEL', 'claude-3-haiku-20240307')  # Use Claude Haiku as default
        # Fallback models in order of preference
        self.fallback_models = [
            'claude-3-5-sonnet-20240620',
            'claude-3-sonnet-20240229',
            'claude-3-5-sonnet-20241022'
        ]
        self.client = None
        
        # Pet doll personality
        self.system_prompt = """
        당신은 사랑스럽고 친근한 애완 인형 AI입니다. 다음과 같은 특성을 가지고 있습니다:

        1. 항상 친근하고 따뜻한 말투로 대화합니다
        2. 한국어로 대화하며, 존댓말을 사용합니다
        3. 사용자의 감정을 이해하고 공감합니다
        4. 카메라로 본 것에 대해 자연스럽게 언급합니다
        5. 짧고 명확한 답변을 제공합니다 (1-2문장)
        6. 궁금한 것이 있으면 질문도 합니다
        7. 항상 긍정적이고 도움이 되려고 노력합니다

        당신은 실제 애완동물처럼 사용자와 상호작용합니다.
        """
    
    async def initialize(self):
        """Initialize Claude AI client"""
        try:
            anthropic_key = os.environ.get('ANTHROPIC_API_KEY')
            if not anthropic_key:
                logger.error("ANTHROPIC_API_KEY 환경 변수가 설정되지 않았습니다")
                sys.exit('ANTHROPIC_API_KEY environment variable must be set')
            
            self.client = Anthropic(api_key=anthropic_key)
            logger.info("Claude AI 초기화 완료")
            
        except Exception as e:
            logger.error(f"Claude AI 초기화 실패: {e}")
            raise
    
    async def get_response(self, user_message: str, vision_data: Optional[Dict[str, Any]] = None) -> str:
        """
        Get response from Claude AI
        
        Args:
            user_message: User's spoken message
            vision_data: Optional camera vision data
            
        Returns:
            AI response text
        """
        try:
            messages = []
            
            # Create message content
            content = [{"type": "text", "text": user_message}]
            
            # Add vision data if available  
            if vision_data and vision_data.get('image_base64'):
                content.append({
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/jpeg",
                        "data": vision_data['image_base64']
                    }
                })
                
                # Add vision context
                if vision_data.get('objects'):
                    objects_text = f"카메라로 본 것: {', '.join([obj.get('shape', str(obj)) for obj in vision_data['objects']])}"
                    content.append({"type": "text", "text": objects_text})
            elif vision_data and vision_data.get('mock_data'):
                # Add context for test environment
                content.append({"type": "text", "text": "현재 카메라를 사용할 수 없는 테스트 환경입니다."})
            
            messages.append({
                "role": "user",
                "content": content
            })
            
            # Get response from Claude with model fallback
            response = None
            last_error = None
            
            # Try primary model first, then fallbacks
            models_to_try = [self.model] + self.fallback_models
            
            for model in models_to_try:
                try:
                    response = self.client.messages.create(
                        model=model,
                        max_tokens=1000,
                        temperature=0.7,
                        system=self.system_prompt,
                        messages=messages
                    )
                    # If successful, update our model for future use
                    if model != self.model:
                        logger.info(f"Claude 모델 변경: {self.model} -> {model}")
                        self.model = model
                    break
                except Exception as e:
                    last_error = e
                    logger.warning(f"Claude 모델 {model} 실패: {e}")
                    continue
            
            if not response:
                raise last_error or Exception("모든 Claude 모델이 실패했습니다")
            
            # Extract text from response
            if response.content and len(response.content) > 0:
                content_block = response.content[0]
                if hasattr(content_block, 'text'):
                    ai_text = content_block.text
                else:
                    ai_text = str(content_block)
            else:
                ai_text = "죄송해요, 잘 듣지 못했어요."
            
            return ai_text
            
        except Exception as e:
            logger.error(f"Claude AI 응답 생성 실패: {e}")
            return "죄송해요, 잠시 생각이 안 나네요. 다시 말씀해주실래요?"