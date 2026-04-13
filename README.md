# HWP → Markdown 변환기

한글 파일(.hwp)을 마크다운(.md)으로 변환하는 웹 애플리케이션입니다.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Flask](https://img.shields.io/badge/Flask-3.x-green)

## 기능

- **개별 파일 업로드**: HWP 파일을 하나 또는 여러 개 선택하여 변환
- **폴더 업로드**: 폴더를 통째로 선택하면 내부의 HWP 파일을 일괄 변환
- **드래그 앤 드롭**: 파일을 드래그하여 업로드
- **자동 다운로드**: 단일 파일은 `.md`로, 복수 파일은 `.zip`으로 다운로드

## 기술 스택

- [Flask](https://flask.palletsprojects.com/) - 웹 프레임워크
- [MarkItDown](https://github.com/microsoft/markitdown) - Microsoft의 문서→마크다운 변환 엔진
- [markitdown-hwp](https://github.com/docpler/markitdown-hwp) - HWP 파일 지원 플러그인
- [docpler](https://pypi.org/project/docpler/) - HWP 파싱 엔진

## 설치 및 실행

> **Python 3.10~3.13** 필요 (docpler가 3.14를 아직 지원하지 않음)

```bash
# 클론
git clone https://github.com/<your-username>/0413_hwp_to_md.git
cd 0413_hwp_to_md

# 가상환경 생성 및 활성화
python3.12 -m venv .venv
source .venv/bin/activate

# 의존성 설치
pip install -r requirements.txt

# 실행
python app.py
```

브라우저에서 http://localhost:5000 접속

## 사용법

1. **개별 파일** 또는 **폴더** 탭을 선택
2. 파일을 드래그하거나 클릭하여 HWP 파일 선택
3. **변환하기** 버튼 클릭
4. 변환된 마크다운 파일이 자동으로 다운로드됨

## 프로젝트 구조

```
├── app.py              # Flask 서버 (메인 애플리케이션)
├── requirements.txt    # Python 의존성
├── templates/
│   └── index.html      # 메인 페이지 템플릿
├── static/
│   └── style.css       # 스타일시트
└── .gitignore
```

## License

MIT
