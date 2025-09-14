# 애완 인형 AI 어시스턴트 🤖

라즈베리파이 5 기반의 지능형 대화형 애완 인형 프로젝트

## 🌟 주요 기능

- 🎙️ **음성 인식**: 한국어/영어 음성 입력 처리
- 🗣️ **음성 합성**: 한국어 여성 음성 출력 (Edge-TTS)
- 🤖 **AI 대화**: Claude AI를 통한 자연스러운 한국어 대화
- 📷 **컴퓨터 비전**: 얼굴 및 객체 인식 (OpenCV)
- 🎯 **라즈베리파이 5 최적화**: Pi 5 하드웨어 전용 설계

## 🛠️ 하드웨어 요구사항

- 라즈베리파이 5 (4GB RAM 이상 권장)
- 라즈베리파이 카메라 모듈 3
- USB 사운드카드
- 마이크 (USB 또는 3.5mm)
- 스피커 또는 헤드폰

## 🚀 빠른 시작

### Replit에서 테스트

```bash
# 현재 Replit에서 실행 중입니다
# Pet Doll 워크플로우를 확인하세요
```

### 라즈베리파이 5 설치

1. **시스템 업데이트**
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-pip python3-venv git portaudio19-dev python3-dev
```

2. **프로젝트 설치**
```bash
git clone https://github.com/your-username/pet-doll-ai.git
cd pet-doll-ai
python3 -m venv pet-doll-env
source pet-doll-env/bin/activate
pip install -r requirements.txt
```

3. **API 키 설정**
```bash
export ANTHROPIC_API_KEY="your_api_key_here"
```

4. **실행**
```bash
python main.py
```

## 📁 프로젝트 구조

```
pet-doll-ai/
├── main.py                 # 메인 애플리케이션
├── modules/                # 핵심 모듈들
│   ├── claude_ai.py        # Claude AI 대화 처리
│   ├── text_to_speech.py   # 한국어 음성 합성
│   ├── voice_recognition.py # 음성 인식
│   └── camera_vision.py    # 카메라 및 비전 처리
├── requirements.txt        # Python 의존성
├── 설치가이드.md           # 상세 설치 가이드
└── README.md              # 프로젝트 설명
```

## 🎯 사용법

1. **음성으로 대화**: "안녕하세요", "날씨가 어때?" 등
2. **종료**: "종료", "끝", "그만" 등의 명령어
3. **시각 인식**: 카메라를 통한 객체/얼굴 자동 인식

## 🔧 구성 옵션

### AI 모델 변경
```bash
export ANTHROPIC_MODEL="claude-3-sonnet-20240229"  # 더 고급 모델 사용
```

### 음성 설정
- 음성 종류: `modules/text_to_speech.py`에서 `self.voice` 변경
- 말하기 속도: `self.rate` 조정
- 볼륨: `self.volume` 조정

## 🧪 테스트 모드

하드웨어 없이도 테스트 가능:
- 마이크/카메라 없을 때 자동으로 테스트 모드 활성화
- API 호출 최소화로 비용 절약
- 모의 응답으로 기능 검증

## 🛡️ 보안

- API 키는 환경 변수로 관리
- 하드웨어 장애 시 우아한 성능 저하
- 테스트 환경에서 API 호출 자동 차단

## 📋 의존성

- **AI**: anthropic (Claude API)
- **음성 합성**: edge-tts
- **음성 인식**: SpeechRecognition, PyAudio
- **컴퓨터 비전**: opencv-python
- **이미지 처리**: Pillow, NumPy

## 🔄 시스템 서비스 등록

부팅 시 자동 시작:
```bash
sudo systemctl enable pet-doll.service
sudo systemctl start pet-doll.service
```

## 🐛 문제 해결

자세한 문제 해결 가이드는 `설치가이드.md`를 참조하세요.

## 📝 라이선스

MIT License

## 🤝 기여

Issue 등록 및 Pull Request 환영합니다!

---

**즐거운 AI 애완 인형과의 시간 되세요!** 🐾❤️