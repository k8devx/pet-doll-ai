"""
Camera Vision module for object and face recognition
Uses OpenCV and Raspberry Pi Camera Module 3
"""

import cv2
import numpy as np
import logging
import asyncio
import base64
from typing import Optional, Dict, Any, List
import os
from pathlib import Path

logger = logging.getLogger(__name__)

class CameraVision:
    """Camera vision handler for object and face recognition"""
    
    def __init__(self):
        self.camera = None
        self.face_cascade = None
        
        # Camera settings for Raspberry Pi Camera Module 3
        self.camera_index = 0  # Default camera
        self.image_width = 640
        self.image_height = 480
        self.fps = 30
        
        # Object detection (simple color-based detection)
        self.color_ranges = {
            'red': ([0, 50, 50], [10, 255, 255]),
            'blue': ([100, 50, 50], [130, 255, 255]),
            'green': ([40, 50, 50], [80, 255, 255]),
            'yellow': ([20, 50, 50], [30, 255, 255]),
        }
    
    async def initialize(self):
        """Initialize camera and vision systems"""
        try:
            # Initialize camera
            await self._init_camera()
            
            # Load face detection cascade
            await self._init_face_detection()
            
            logger.info("카메라 비전 시스템 초기화 완료")
            
        except Exception as e:
            logger.warning(f"카메라 초기화 실패 (테스트 환경에서는 정상): {e}")
            # Don't raise exception - allow app to run without camera for testing
            self.camera = None
    
    async def _init_camera(self):
        """Initialize camera for Raspberry Pi"""
        try:
            # Try to open camera
            self.camera = cv2.VideoCapture(self.camera_index)
            
            if not self.camera.isOpened():
                # Try libcamera for Raspberry Pi OS Bullseye and later
                self.camera = cv2.VideoCapture(self.camera_index, cv2.CAP_V4L2)
            
            if not self.camera.isOpened():
                raise Exception("카메라를 열 수 없습니다")
            
            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.image_width)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.image_height)
            self.camera.set(cv2.CAP_PROP_FPS, self.fps)
            
            # Test camera capture
            ret, frame = self.camera.read()
            if not ret:
                raise Exception("카메라에서 이미지를 읽을 수 없습니다")
            
            logger.info(f"카메라 초기화 성공 ({self.image_width}x{self.image_height})")
            
        except Exception as e:
            logger.error(f"카메라 초기화 실패: {e}")
            raise
    
    async def _init_face_detection(self):
        """Initialize face detection"""
        try:
            # Load OpenCV face detection cascade
            try:
                cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            except AttributeError:
                # Fallback for older OpenCV versions
                cascade_path = '/usr/share/opencv4/haarcascades/haarcascade_frontalface_default.xml'
            
            if not os.path.exists(cascade_path):
                logger.warning("Haar cascade 파일을 찾을 수 없습니다. 얼굴 인식이 제한될 수 있습니다.")
                return
            
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            
            if self.face_cascade.empty():
                raise Exception("얼굴 검출 모델을 로드할 수 없습니다")
            
            logger.info("얼굴 검출 시스템 초기화 완료")
            
        except Exception as e:
            logger.error(f"얼굴 검출 초기화 실패: {e}")
            # Don't raise - face detection is optional
    
    async def capture_and_analyze(self) -> Optional[Dict[str, Any]]:
        """
        Capture image and analyze for objects and faces
        
        Returns:
            Dictionary containing analysis results and image data
        """
        try:
            if not self.camera or not self.camera.isOpened():
                logger.info("카메라를 사용할 수 없습니다 (테스트 환경)")
                # Return mock data for testing without camera
                return {
                    'image_base64': None,
                    'faces': [],
                    'objects': [],
                    'colors': [],
                    'timestamp': asyncio.get_event_loop().time(),
                    'mock_data': True
                }
            
            # Capture frame
            ret, frame = self.camera.read()
            if not ret:
                logger.warning("카메라에서 이미지를 캡처할 수 없습니다")
                return None
            
            # Analyze the frame
            analysis_result = await self._analyze_frame(frame)
            
            # Convert frame to base64 for AI
            _, buffer = cv2.imencode('.jpg', frame)
            image_base64 = base64.b64encode(buffer).decode('utf-8')
            
            result = {
                'image_base64': image_base64,
                'faces': analysis_result.get('faces', []),
                'objects': analysis_result.get('objects', []),
                'colors': analysis_result.get('colors', []),
                'timestamp': asyncio.get_event_loop().time()
            }
            
            logger.info(f"이미지 분석 완료: {len(result['faces'])}개 얼굴, {len(result['objects'])}개 객체")
            
            return result
            
        except Exception as e:
            logger.error(f"이미지 캡처 및 분석 실패: {e}")
            return None
    
    async def _analyze_frame(self, frame: np.ndarray) -> Dict[str, Any]:
        """
        Analyze frame for faces, objects, and colors
        
        Args:
            frame: OpenCV image frame
            
        Returns:
            Analysis results
        """
        result = {
            'faces': [],
            'objects': [],
            'colors': []
        }
        
        try:
            # Convert to different color spaces
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            
            # Face detection
            if self.face_cascade is not None:
                faces = self.face_cascade.detectMultiScale(
                    gray, 
                    scaleFactor=1.1, 
                    minNeighbors=5, 
                    minSize=(30, 30)
                )
                
                for (x, y, w, h) in faces:
                    result['faces'].append({
                        'x': int(x), 'y': int(y), 
                        'width': int(w), 'height': int(h)
                    })
            
            # Color detection
            detected_colors = []
            for color_name, (lower, upper) in self.color_ranges.items():
                lower = np.array(lower)
                upper = np.array(upper)
                
                mask = cv2.inRange(hsv, lower, upper)
                contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                
                # Filter out small contours
                large_contours = [c for c in contours if cv2.contourArea(c) > 500]
                
                if large_contours:
                    detected_colors.append(color_name)
            
            result['colors'] = detected_colors
            
            # Simple object detection based on contours
            # Convert to grayscale for edge detection
            edges = cv2.Canny(gray, 50, 150)
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            objects = []
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 1000:  # Filter out small objects
                    x, y, w, h = cv2.boundingRect(contour)
                    aspect_ratio = float(w) / h
                    
                    # Simple shape classification
                    if 0.95 <= aspect_ratio <= 1.05:
                        shape = "사각형"
                    elif aspect_ratio > 1.5:
                        shape = "긴 물체"
                    else:
                        shape = "물체"
                    
                    objects.append({
                        'shape': shape,
                        'area': int(area),
                        'position': {'x': int(x), 'y': int(y), 'w': int(w), 'h': int(h)}
                    })
            
            # Sort objects by area (largest first)
            objects.sort(key=lambda x: x['area'], reverse=True)
            result['objects'] = objects[:5]  # Keep top 5 objects
            
        except Exception as e:
            logger.error(f"프레임 분석 중 오류: {e}")
        
        return result
    
    async def cleanup(self):
        """Cleanup camera resources"""
        try:
            if self.camera:
                self.camera.release()
                self.camera = None
            logger.info("카메라 리소스 정리 완료")
        except Exception as e:
            logger.error(f"카메라 정리 중 오류: {e}")
    
    def get_camera_info(self) -> Dict[str, Any]:
        """Get camera information"""
        if not self.camera or not self.camera.isOpened():
            return {}
        
        return {
            'width': int(self.camera.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(self.camera.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'fps': int(self.camera.get(cv2.CAP_PROP_FPS)),
            'format': self.camera.get(cv2.CAP_PROP_FORMAT)
        }