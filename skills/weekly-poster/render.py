#!/usr/bin/env python3
"""weekly-poster: 기수·제목·색·삽화로 포스터 HTML과 PNG(1080x1350)를 만든다. 표준 라이브러리만 사용.

  python render.py --issue 2기 --title "소설 덕후 모임" --art "C:/경로/삽화_2기.jpg" \
      [--author 허송세월] [--bottom "4주(격주)"] [--bg "#6B1A2B"] [--cover "#F1E7DB"] \
      [--bar "#9C2B42"] [--text "#111111"] [--shadow "rgba(25,0,8,.55)"] [--name "소설 덕후 모임_2기"]

결과: 삽화가 있는 폴더에 <name>.html 과 <name>.png 를 저장한다. 같은 이름이 이미 있으면 --force 없이는 멈춘다.
"""
import argparse, json, os, subprocess, sys, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULTS = {  # 1기(분홍) 기본값
    "bg": "#E585A1", "cover": "#EDE6DE", "bar": "#F29EC2", "text": "#111111", "shadow": "rgba(90,20,40,.38)",
    "author": "허송세월", "bottom": "4주(격주)",
}
FONTS = {"title": '"Nanum Myeongjo","Batang","AppleMyungjo",serif',
         "small": '"Malgun Gothic","Apple SD Gothic Neo",sans-serif'}

def find_chrome():
    for p in [os.environ.get("CHROME_PATH", ""),
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]:
        if p and os.path.isfile(p): return p
    for n in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge"):
        w = shutil.which(n)
        if w: return w
    sys.exit("Chrome 또는 Edge를 찾지 못했습니다. CHROME_PATH 환경변수에 실행 파일 경로를 지정하세요.")

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--issue", required=True); a.add_argument("--title", required=True)
    a.add_argument("--art", required=True)
    a.add_argument("--author"); a.add_argument("--bottom")
    for k in ("bg", "cover", "bar", "text", "shadow"): a.add_argument("--" + k)
    a.add_argument("--name"); a.add_argument("--force", action="store_true")
    o = a.parse_args()

    art = os.path.abspath(o.art)
    if not os.path.isfile(art): sys.exit("삽화 파일이 없습니다: " + art)
    folder = os.path.dirname(art)
    name = o.name or f"{o.title}_{o.issue}"
    html_p, png_p = os.path.join(folder, name + ".html"), os.path.join(folder, name + ".png")
    if not o.force and (os.path.exists(html_p) or os.path.exists(png_p)):
        sys.exit("같은 이름의 파일이 이미 있습니다. 다른 --name을 쓰거나 --force로 덮어쓰세요: " + name)

    v = {k: (getattr(o, k) or DEFAULTS[k]) for k in DEFAULTS}
    cfg = {
        "colors": {"background": v["bg"], "cover": v["cover"], "bar": v["bar"], "text": v["text"], "shadow": v["shadow"]},
        "text": {"tag": o.issue, "title": o.title, "author": v["author"], "bottom": v["bottom"]},
        "image": os.path.basename(art), "imagePosition": "50% 50%", "fonts": FONTS,
    }
    t = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    body = json.dumps(cfg, ensure_ascii=False, indent=2)
    t = t.replace("/*POSTER_CONFIG*/ {}", body).replace("/*POSTER_TITLE*/", f"{o.title} {o.issue}")
    open(html_p, "w", encoding="utf-8").write(t)

    url = "file:///" + html_p.replace("\\", "/").replace(" ", "%20")
    r = subprocess.run([find_chrome(), "--headless", "--disable-gpu", "--hide-scrollbars",
                        "--force-device-scale-factor=1", "--window-size=1080,1350",
                        "--screenshot=" + png_p, url], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if not os.path.isfile(png_p): sys.exit("PNG 저장 실패:\n" + r.stderr[-500:])
    print("HTML:", html_p); print("PNG :", png_p)

if __name__ == "__main__":
    main()
