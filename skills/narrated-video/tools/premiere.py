"""렌더한 영상, 내레이션, 효과음을 Premiere 시퀀스 XML 하나로 묶는다. 세로와 가로, 30fps와 60fps 모두.
  python premiere.py <프로젝트> <렌더.mp4> <효과음 폴더> [--name "시퀀스 이름"]    # 효과음 폴더 = build-sfx.py --tracks의 출력
V1 = 렌더 영상(소리는 빼고 그림만), A1 = 내레이션 원본 WAV, A2부터 = 효과음 트랙. 모두 0초에서 시작하고 시퀀스 크기는 영상을 따른다.
"""
import argparse, os, re
from urllib.parse import quote, unquote
from xml.dom import minidom
from xml.sax.saxutils import escape
from film import probe
ap = argparse.ArgumentParser()
for n in ("project", "video", "sfx"): ap.add_argument(n)
ap.add_argument("--name")
o = ap.parse_args()
root, video, out = map(os.path.abspath, (o.project, o.video, o.sfx))
name = o.name or os.path.basename(root)
voice = os.path.join(root, "assets", "audio", "narration.wav")
FPS = 60  # 시퀀스. 효과음 클립이 60분의 1초에 맞춰져 있다
url = lambda f: "file://localhost/" + quote(os.path.abspath(f).replace("\\", "/"))
rate = lambda n: f"<rate><timebase>{n}</timebase><ntsc>FALSE</ntsc></rate>"
v = next(s for s in probe(video)["streams"] if s["codec_type"] == "video")
info = probe(voice); a, alen = info["streams"][0], float(info["format"]["duration"])
num, den = map(int, v["avg_frame_rate"].split("/")); vfps = num // den
assert num % den == 0 and FPS % vfps == 0, f"영상이 {v['avg_frame_rate']}fps다. 30이나 60이어야 한다"
assert a["sample_rate"] == "48000" and a["channels"] == 2, f"내레이션이 {a['sample_rate']}Hz {a['channels']}채널이다. 48kHz 스테레오 사본을 쓴다"
count = int(v["nb_frames"]); vn, an = count * FPS // vfps, int(alen * FPS)
x = open(os.path.join(out, "효과음 (트랙 분리).xml"), encoding="utf-8").read()
x, k = re.subn(r"<width>\d+</width><height>\d+</height>", f"<width>{v['width']}</width><height>{v['height']}</height>", x, count=1)
assert k == 1
film = escape(os.path.basename(video))
shot = (f'<track><clipitem id="v0"><masterclipid>mv</masterclipid><name>{film}</name><enabled>TRUE</enabled><duration>{vn}</duration>{rate(FPS)}'
        f'<start>0</start><end>{vn}</end><in>0</in><out>{vn}</out><file id="fv"><name>{film}</name><pathurl>{url(video)}</pathurl>{rate(vfps)}'
        f'<duration>{count}</duration><media><video><samplecharacteristics>{rate(vfps)}<width>{v["width"]}</width><height>{v["height"]}</height><pixelaspectratio>square</pixelaspectratio>'
        '</samplecharacteristics></video><audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>2</channelcount></audio></media></file>'
        '<sourcetrack><mediatype>video</mediatype><trackindex>1</trackindex></sourcetrack></clipitem><enabled>TRUE</enabled><locked>FALSE</locked></track>')
links = "".join(f'<link><linkclipref>n0-{q}</linkclipref><mediatype>audio</mediatype><trackindex>{q}</trackindex><clipindex>1</clipindex><groupindex>1</groupindex></link>' for q in (1, 2))
talk = ""
for ch in (1, 2):
    file = '<file id="fn"/>' if ch == 2 else (f'<file id="fn"><name>narration.wav</name><pathurl>{url(voice)}</pathurl>{rate(FPS)}<duration>{an}</duration><media><audio>'
           '<samplecharacteristics><depth>24</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>2</channelcount></audio></media></file>')
    talk += (f'<track TL.SQTrackShy="0" premiereTrackType="Stereo" currentExplodedTrackIndex="{ch - 1}" totalExplodedTrackCount="2"><clipitem id="n0-{ch}" premiereChannelType="stereo">'
             f'<masterclipid>mn</masterclipid><name>내레이션</name><enabled>TRUE</enabled><duration>{an}</duration>{rate(FPS)}<start>0</start><end>{an}</end><in>0</in><out>{an}</out>{file}'
             f'<sourcetrack><mediatype>audio</mediatype><trackindex>{ch}</trackindex></sourcetrack>{links}</clipitem>'
             f'<enabled>TRUE</enabled><locked>FALSE</locked><outputchannelindex>{ch}</outputchannelindex></track>\n')
# 효과음 트랙은 내레이션(좌우 두 줄) 다음으로 밀린다
x = re.sub(r"(<linkclipref>c\d+-\d</linkclipref><mediatype>audio</mediatype><trackindex>)(\d+)", lambda m: m[1] + str(int(m[2]) + 2), x)
for old, new in (("<track/></video>", shot + "</video>"), ("\n<track TL.", "\n" + talk + "<track TL."), ('id="sfx"><name>효과음 (트랙 분리)', f'id="film"><name>{escape(name)}')):
    assert old in x, old
    x = x.replace(old, new, 1)
x = re.sub(r"(</name><duration>)\d+", lambda m: m[1] + str(max(vn, an)), x, count=1)
d = minidom.parseString(x.encode("utf-8"))
for p in d.getElementsByTagName("pathurl"):
    f = unquote(p.firstChild.data.replace("file://localhost/", ""))
    assert os.path.exists(f), f
dst = os.path.join(out, f"{name} (영상+내레이션+효과음).xml")
open(dst, "w", encoding="utf-8", newline="\n").write(x)
print(f"{dst}\n{v['width']}x{v['height']} 영상 {count / vfps:.2f}초 {vfps}fps, 내레이션 {alen:.2f}초, 효과음", sum(c.getAttribute("id").startswith("c") and c.getAttribute("id").endswith("-1") for c in d.getElementsByTagName("clipitem")), "개")
