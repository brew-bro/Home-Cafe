#!/usr/bin/env python3
"""2026-12-28 글용 인포그래픽 2장 (크롬 연말 정리 체크리스트 카드 / 그라인더 영점·청소·미분 카드)."""
import os
import re
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf"
W = 1200
M = 70
CW = W - M * 2


def font(size):
    return ImageFont.truetype(FONT, size)


TOKEN_RE = re.compile(r"[A-Za-z0-9\u00b5%./:_~+\-]+") 


def wrap(draw, text, fnt, max_w):
    """줄바꿈: 영문·숫자 덩어리는 중간에서 끊지 않는다."""
    lines = []
    for para in text.split("\n"):
        if not para:
            lines.append("")
            continue
        tokens = []
        pos = 0
        for m in TOKEN_RE.finditer(para):
            tokens.extend(list(para[pos:m.start()]))
            tokens.append(m.group())
            pos = m.end()
        tokens.extend(list(para[pos:]))
        cur = ""
        for tok in tokens:
            if draw.textlength(cur + tok, font=fnt) <= max_w:
                cur += tok
            else:
                if tok.isspace():
                    lines.append(cur.rstrip())
                    cur = ""
                    continue
                if cur.strip() == "" and draw.textlength(tok, font=fnt) > max_w:
                    for ch in tok:
                        if draw.textlength(cur + ch, font=fnt) <= max_w:
                            cur += ch
                        else:
                            lines.append(cur)
                            cur = ch
                else:
                    lines.append(cur.rstrip())
                    cur = tok
        lines.append(cur.rstrip())
    return lines


def draw_text_block(draw, x, y, text, fnt, fill, max_w, lh=1.35, align="left"):
    lines = wrap(draw, text, fnt, max_w)
    step = int(fnt.size * lh)
    for ln in lines:
        if align == "center":
            tw = draw.textlength(ln, font=fnt)
            draw.text((x + (max_w - tw) / 2, y), ln, font=fnt, fill=fill)
        else:
            draw.text((x, y), ln, font=fnt, fill=fill)
        y += step
    return y


def text_height(draw, text, fnt, max_w, lh=1.35):
    return len(wrap(draw, text, fnt, max_w)) * int(fnt.size * lh)


class Canvas:
    def __init__(self, bg=(244, 247, 250), accent=(43, 108, 176), light=(226, 236, 246)):
        self.img = Image.new("RGB", (W, 7600), bg)
        self.d = ImageDraw.Draw(self.img)
        self.y = 0
        self.accent = accent
        self.light = light

    def space(self, h):
        self.y += h

    def header(self, title, sub_lines):
        d = self.d
        h = 150 + 44 * len(sub_lines) + 20
        d.rectangle([0, 0, W, h], fill=(232, 239, 247))
        d.rectangle([0, h - 8, W, h], fill=self.accent)
        y = 50
        d.text((M, y), title, font=font(54), fill=(24, 36, 48))
        y += 82
        for s in sub_lines:
            d.text((M, y), s, font=font(24), fill=(72, 88, 102))
            y += 40
        self.y = h + 34

    def h2(self, num, title):
        d = self.d
        d.text((M, self.y), num, font=font(40), fill=self.accent)
        nw = d.textlength(num + " ", font=font(40))
        d.text((M + nw, self.y), title, font=font(40), fill=self.accent)
        self.y += 58
        d.line([M, self.y, M + CW, self.y], fill=self.accent, width=3)
        self.y += 18

    def para(self, text, size=26, fill=(58, 70, 82), gap=10, lh=1.42):
        self.y = draw_text_block(self.d, M, self.y, text, font(size), fill, CW, lh=lh)
        self.y += gap

    def cards(self, items, cols=2, gap=18, pad=20, title_size=28, body_size=23, fill_bg=(255, 255, 255)):
        d = self.d
        cw = (CW - gap * (cols - 1)) // cols
        rows = [items[i:i + cols] for i in range(0, len(items), cols)]
        for row in rows:
            heights = []
            for t, b in row:
                th = text_height(d, t, font(title_size), cw - pad * 2)
                bh = text_height(d, b, font(body_size), cw - pad * 2)
                heights.append(pad + th + 8 + bh + pad)
            rh = max(heights)
            for i, (t, b) in enumerate(row):
                x = M + i * (cw + gap)
                d.rounded_rectangle([x, self.y, x + cw, self.y + rh], radius=12, fill=fill_bg, outline=(208, 220, 232), width=2)
                d.rectangle([x, self.y, x + 6, self.y + rh], fill=self.accent)
                yy = self.y + pad
                yy = draw_text_block(d, x + pad, yy, t, font(title_size), self.accent, cw - pad * 2)
                yy += 8
                draw_text_block(d, x + pad, yy, b, font(body_size), (60, 72, 84), cw - pad * 2)
            self.y += rh + gap
        self.y += 4

    def table(self, headers, rows, widths, size=24, head_size=25, first_bold=True):
        d = self.d
        x0 = M
        total = sum(widths)
        widths = [int(w * CW / total) for w in widths]
        widths[-1] = CW - sum(widths[:-1])
        padx, pady = 14, 12
        hh = max(text_height(d, h, font(head_size), widths[i] - padx * 2, 1.3) for i, h in enumerate(headers)) + pady * 2
        d.rectangle([x0, self.y, x0 + CW, self.y + hh], fill=self.light)
        x = x0
        for i, h in enumerate(headers):
            draw_text_block(d, x + padx, self.y + pady, h, font(head_size), (30, 52, 76), widths[i] - padx * 2, lh=1.3)
            x += widths[i]
        self.y += hh
        for ri, row in enumerate(rows):
            rh = max(text_height(d, c, font(size), widths[i] - padx * 2, 1.35) for i, c in enumerate(row)) + pady * 2
            bg = (255, 255, 255) if ri % 2 == 0 else (240, 245, 250)
            d.rectangle([x0, self.y, x0 + CW, self.y + rh], fill=bg)
            x = x0
            for i, c in enumerate(row):
                fill = (28, 48, 70) if (i == 0 and first_bold) else (58, 70, 82)
                draw_text_block(d, x + padx, self.y + pady, c, font(size), fill, widths[i] - padx * 2, lh=1.35)
                x += widths[i]
            d.line([x0, self.y + rh, x0 + CW, self.y + rh], fill=(212, 222, 232), width=1)
            self.y += rh
        d.rectangle([x0, self.y - 1, x0 + CW, self.y], fill=(150, 168, 186))
        self.y += 22

    def steps(self, items, size=26):
        d = self.d
        for i, t in enumerate(items, 1):
            d.text((M, self.y), str(i), font=font(size), fill=self.accent)
            self.y = draw_text_block(d, M + 42, self.y, t, font(size), (52, 66, 80), CW - 42, lh=1.4) + 8
        self.y += 10

    def footer(self, line):
        d = self.d
        self.y += 8
        d.line([M, self.y, M + CW, self.y], fill=(190, 204, 218), width=2)
        self.y += 20
        self.y = draw_text_block(d, M, self.y, line, font(22), (110, 124, 138), CW, lh=1.45)
        self.y += 40

    def save(self, path):
        h = self.y
        img = self.img.crop((0, 0, W, h))
        img.save(path, "JPEG", quality=93, optimize=True)
        print(path, img.size)


def make_browser_card():
    c = Canvas(bg=(244, 247, 250), accent=(37, 99, 168), light=(222, 234, 247))
    c.header(
        "크롬 연말 정리 10분 체크리스트",
        [
            "기준일 2026.12.28 · Chrome 고객센터·Chrome for Developers·Microsoft/Apple 지원 문서 대조",
            "데스크톱 Chrome 기준 · 모바일 Chrome에는 성능 설정(메모리 절약) 메뉴가 없음",
            "메뉴 이름과 위치는 Chrome 버전·언어·지역에 따라 조금 다를 수 있음",
        ],
    )
    c.h2("01", "안전 확인(Safety Check)이 자동으로 보는 것")
    c.cards(
        [
            ("유출·재사용·취약 비밀번호", "Google 비밀번호 관리자에 저장된 비밀번호를 정보 유출 목록과 대조해 경고합니다."),
            ("세이프 브라우징 상태", "표준 보호 모드·향상된 보호 모드 설정을 확인하고 필요하면 검토를 안내합니다."),
            ("Chrome 업데이트", "최신 보안 업데이트가 적용됐는지 확인하고 업데이트를 안내합니다."),
            ("원치 않는 알림", "알림 권한을 검토하라는 안내를 띄우고, 기만 사이트의 알림 권한은 자동으로 회수합니다."),
            ("사용하지 않는 사이트 권한", "최근에 쓰지 않은 사이트의 카메라·위치·알림 권한을 정리합니다."),
            ("유해할 수 있는 확장 프로그램", "보안 위험이 될 수 있는 확장을 경고하고 삭제 화면으로 안내합니다(데스크톱)."),
        ],
        cols=2,
    )
    c.h2("02", "비밀번호 진단 — 세 갈래")
    c.table(
        ["결과", "뜻", "할 일"],
        [
            ["유출된 비밀번호", "정보 유출 목록과 일치하는 아이디·비밀번호 조합", "가장 먼저 변경. 같은 비밀번호를 쓴 다른 사이트도 함께 변경"],
            ["재사용된 비밀번호", "여러 계정에서 같은 비밀번호를 반복 사용", "계정마다 새 비밀번호로 바꾸고 비밀번호 관리자에 저장"],
            ["취약한 비밀번호", "짧거나 흔한 단어·단순 패턴으로 추측하기 쉬움", "길고 무작위인 비밀번호를 생성해 교체"],
        ],
        widths=[1.9, 3.4, 4.4],
        size=23,
    )
    c.h2("03", "확장 프로그램 사이트 액세스 3단계")
    c.table(
        ["선택지", "뜻", "어울리는 경우"],
        [
            ["클릭 시", "확장 아이콘을 누른 탭·창의 현재 사이트에서만 동작. 탭을 닫으면 다시 선택", "가끔 쓰는 번역·캡처 도구"],
            ["특정 사이트에서", "허용된 사이트 목록에서만 자동으로 동작", "한두 사이트에서만 쓰는 도구"],
            ["모든 사이트에서", "모든 사이트의 데이터를 자동으로 읽고 변경", "광고 차단처럼 모든 사이트에 필요한 경우만"],
        ],
        widths=[2.0, 4.6, 3.0],
        size=23,
    )
    c.h2("04", "성능 설정 — 탭이 잠드는 방식")
    c.table(
        ["설정", "하는 일"],
        [
            ["메모리 절약 모드", "사용하지 않는 탭을 비활성화해 메모리를 비움. 보통·균형(권장)·최대 3단계. 다시 누르면 새로고침"],
            ["항상 활성 상태로 유지", "제외 목록에 넣은 사이트는 비활성화하지 않음. 목록이 길면 절약 효과가 줄어듦"],
            ["에너지 절약 모드", "배터리 사용 중(또는 20% 이하)일 때 백그라운드 작업과 화면 갱신 속도를 줄임"],
            ["성능 문제 알림", "성능이 느려지면 탭 비활성화를 권하는 알림 표시. 기본 켜짐"],
        ],
        widths=[2.4, 7.6],
        size=23,
    )
    c.para(
        "비활성화되지 않는 탭: 오디오·동영상 재생(통화 포함) · 화면 공유 · 페이지 알림 · 진행 중인 다운로드 · 일부 채운 양식 · 고정한 탭 · USB/블루투스 연결 탭.",
        size=23,
        fill=(72, 88, 102),
    )
    c.h2("05", "10분 체크 순서")
    c.steps(
        [
            "chrome://settings/safetyCheck 에서 안전 확인 결과부터 훑는다.",
            "비밀번호 관리자 > 진단에서 유출·재사용·취약 비밀번호를 바꾼다. 이메일·금융·클라우드부터.",
            "Google 계정 보안 진단(myaccount.google.com/security-checkup)에서 2단계 인증·백업 코드·복구 정보를 확인한다.",
            "패스키는 Google 계정에 추가하고, 공유 기기에는 만들지 않는다.",
            "chrome://extensions 에서 몇 달 안 쓴 확장은 삭제, 범위가 넓으면 사이트 액세스를 '특정 사이트에서'로 줄인다.",
            "chrome://settings/performance 에서 메모리 절약 모드를 켜고 '항상 활성 상태로 유지' 목록을 줄인다.",
            "사이트 설정 > 알림에서 허용 목록을 확인하고, 서드파티 쿠키·사이트 권한을 점검한다.",
            "탭 그룹으로 묶고, 당장 안 볼 그룹은 '그룹 닫기'로 북마크바에 보관한 뒤 탭을 정리한다.",
        ]
    )
    c.footer(
        "안전 확인과 비밀번호 진단은 발견한 문제를 알려 줄 뿐, 설치한 확장 프로그램의 안전을 보증하지는 않습니다. 새 기기·새 2단계 인증 수단은 Google이 신뢰하기까지 최대 7일이 걸릴 수 있고, 유출된 비밀번호 자동 변경은 일부 지원 사이트에서 단계적으로 제공됩니다. Chrome은 2025년 4월 서드파티 쿠키에 대한 새 단독 안내창을 내지 않기로 했고, 사용자가 설정에서 직접 선택합니다. 기준일 2026-12-28. 출처: Google Chrome 고객센터(안전 확인·비밀번호 관리·확장 프로그램·성능·사이트 설정), Google 계정 고객센터, Google 안전 센터, Chrome for Developers, Microsoft Support, Apple 지원."
    )
    c.save("work/blog/images/2026-12-28/02-browser-cleanup-checklist-card.jpg")


def make_grinder_card():
    c = Canvas(bg=(248, 246, 242), accent=(122, 79, 44), light=(238, 228, 216))
    c.header(
        "에스프레소 그라인더 영점·청소·미분 카드",
        [
            "기준일 2026.12.28 · 와블리스 SF64s(64mm 플랫버·1~110 단계) + 브레빌 밤비노 BES450BSS",
            "와블리스 안내·SF64 분해 리뷰·DF64 계열 영점 자료·1Zpresso·KINGrinder 매뉴얼 대조",
            "우리 실측 앵커: SF64s 29→283 · 55→1,070 · 75→1,244µm (언스페셜티, ±80µm 편차)",
        ],
    )
    c.h2("01", "영점과 다른 것들")
    c.cards(
        [
            ("영점(제로 포인트)", "위아래 두 버가 처음 닿는 지점. 분쇄 설정이 아니라 눈금의 기준점입니다."),
            ("표기 0", "다이얼에 인쇄된 0. 실제 버 터치 지점과 다를 수 있어 반드시 확인합니다."),
            ("정렬(Alignment)", "두 버의 면이 얼마나 평평하게 마주 보는지. 영점과 다른 개념입니다."),
            ("우리 개체", "SF64s 버 터치는 눈금 1(2026-11-29 확인). 54mm 밤비노는 30대 눈금이 정상입니다."),
        ],
        cols=2,
    )
    c.h2("02", "SF64s 영점 확인 6단계")
    c.steps(
        [
            "원두와 남은 가루를 비우고 굵은 눈금(예: 40)에서 시작한다.",
            "전원을 켜고 빈 상태로 천천히 가늘게 돌린다.",
            "금속성 소리(chirp)가 같은 눈금에서 반복해서 들리는지 확인한다.",
            "첫 접촉 지점을 찾으면 더 조이지 말고 반 칸~한 칸 굵게 돌려 둔다.",
            "소리가 한 번만 나면 잔여 가루일 수 있어 붓·블로워로 털고 다시 확인한다.",
            "0 아래에는 잠금장치가 없어 1 아래로 내리지 않는다. 손으로 버를 강제로 맞물리지 않는다.",
        ]
    )
    c.h2("03", "청소 주기")
    c.table(
        ["주기", "할 일", "비고"],
        [
            ["매일·분쇄 후", "블로우업 호퍼 2~3회, 토출구·도징컵 붓 털기, 이오나이저 전극 주변 미분 제거(전원 분리 후)", "SF64s는 분해 없이 브러시·블로워 중심"],
            ["주 1~2회", "클리닝 태블릿(그라인즈 등) 35~40g을 중간 굵기로 갈고 원두 40g씩 2회로 헹굼", "분해 청소를 대신하지는 못함"],
            ["월 1회", "상부 버 캐리어 분리 후 버·챔버·오링 주변 붓·진공 청소. 핸드밀은 공식 안내대로 분해", "물·스팀·압축공기 금지, 쌀 사용 비추천"],
            ["원두 교체 시", "새 원두 소량으로 퍼지 분쇄. 강배전 뒤에는 더 자주 청소", "강배전은 오일이 남기 쉬움"],
        ],
        widths=[1.6, 5.6, 2.8],
        size=22,
    )
    c.h2("04", "미분(Fines)을 줄이는 수단")
    c.table(
        ["수단", "원리·수치", "주의"],
        [
            ["RDT", "원두에 미스트 1~2회(연구 10~20µL/g). 정전기·뭉침·잔량 감소", "그라인더에 직접 분사 금지. 과하면 호퍼에 달라붙음"],
            ["느린 투입", "DF64 실험에서 100µm 미만 미분 33%→24~28%, 같은 눈금이 굵어져 추출이 빨라짐", "미분이 항상 줄지는 않음. 한두 눈금 조여야 함"],
            ["버 종류·시즈닝", "코니컬이 미분이 많은 편. 새 버는 날카로워 미분이 많고 5kg 부근에서 크게 줄어듦", "시즈닝으로 모든 미분이 없어지지는 않음"],
            ["정렬", "두 버가 평행하지 않으면 한쪽은 굵게, 한쪽은 가늘게 나옴", "영점과 다른 문제. 마커 테스트 없이 강제 분해 금지"],
            ["바스켓 바닥 종이필터", "하단에 고인 미분층을 막아 더 곱게 갈 수도 있음", "위쪽 53mm 종이는 물 분산용. 카페스톨은 하단용"],
            ["프리인퓨전", "물이 커피를 적셔 미분 이동을 줄이는 데 도움", "밤비노는 8~9초 수동 프리인퓨전(블루밍 4단계)"],
        ],
        widths=[1.7, 4.7, 3.6],
        size=22,
    )
    c.h2("05", "우리 원두 세팅 (실측 확정 3 + 목표 2)")
    c.table(
        ["원두", "도징", "SF64s", "정지 → 최종", "시간"],
        [
            ["엘 카미노", "18g", "29눈금", "30g → 약 35g", "31초(실측 확정)"],
            ["풍요로운 땅", "18g", "26.5눈금", "30g 정지 → 샷 36g", "등록(실측)"],
            ["숲", "17g", "27눈금", "30~31g", "26~30초(실측 확정)"],
            ["디카프리오", "18g", "25~25.5눈금", "30g", "22~25초(목표)"],
            ["다크우드", "18g", "29~30눈금", "35~38g", "30~32초(목표)"],
        ],
        widths=[1.7, 1.1, 1.9, 2.5, 2.8],
        size=22,
    )
    c.footer(
        "영점은 표기 숫자를 맞추는 작업이 아니라 두 버가 처음 닿는 위치를 기준으로 삼는 작업입니다. 같은 눈금에서 갑자기 흐름이 달라지면 분쇄도보다 영점·청소 상태·원두 신선도를 먼저 확인하세요. 추출 세팅 표는 그동안의 실측·목표 기록이고 새 측정·시음 결과가 아닙니다. 출처: 와블리스 SF64 분해 리뷰(네이버 블로그), Grind Logic DF54/DF64 영점, Notchbook(영점·시즈닝), 1Zpresso·KINGrinder 공식 매뉴얼, Kaffeemacher slow feeding 실험, Barista Hustle Fines Migration, SCA 정전기 기사, Mahlkonig/비엘코리아 청소 안내, 홈카페 앱 추출 기록(2026.11.29~12.16)."
    )
    c.save("work/blog/images/2026-12-28-homecafe/02-grinder-zero-cleaning-card.jpg")


if __name__ == "__main__":
    os.makedirs("work/blog/images/2026-12-28", exist_ok=True)
    os.makedirs("work/blog/images/2026-12-28-homecafe", exist_ok=True)
    make_browser_card()
    make_grinder_card()
