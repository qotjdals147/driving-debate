# 운전·주차 논쟁 (driving-debate)

고속도로·주차장·조수석·교차로·도로 매너에서 의견이 갈리는 장면 105개를 카드로 보여 주는 무료 찬반 토론 웹앱입니다.

- 주소: https://driving-debate.pages.dev
- 5개 갈래 × 21문항: 고속도로·차선 / 주차·아파트 / 동승자·조수석 / 시내·교차로 / 매너·사고
- 기능: 중복 없는 셔플 큐, 이전·다음(버튼·스와이프·키보드), 기기 안에서만 집계되는 양쪽 투표, `?q=ID` 문항 딥링크, `?f=갈래` 필터 딥링크, 공유
- 저장: `localStorage`의 `ap_driving_debate_v1` 키만 사용 (서버 없음)
- 구성: `index.html`, `data.js`(문항), `app.js`(공통 엔진), `styles.css`, `privacy/`, `terms/`, `ads.txt`, `robots.txt`, `sitemap.xml`, `og.png`

## 문항 고치기

문항 원본은 `tools/items_*.py`(갈래별)에 있고, `tools/content.py`가 모읍니다.

    python3 tools/build.py      # data.js 재생성 + 검증(105문항 · 5×21 · 중복 0 · 개인정보 0)
    python3 tools/make_og.py    # og.png 재생성

## 배포

Cloudflare Pages(앱팩 공용 계정)에 정적 파일을 그대로 올리는 방식입니다. 빌드 단계는 없습니다.
대시보드의 *Create deployment → zip 업로드 → Save and deploy* 로 배포하며, 업로드 zip에는 `tools/`와 `README.md`를 넣지 않습니다.
