"""Import one of the curated HyperFrames ink MOVs. Outputs HTML/GSAP and a local RGBA sheet."""
from argparse import ArgumentParser
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json, math, re, subprocess

GUIDE = Path(__file__).resolve().parents[1] / "references" / "handdrawn.md"
ROOT = Path("F:/youtube_source/11_모션_오버레이")


def lookup(root):
    text = GUIDE.read_text(encoding="utf-8-sig")
    groups = dict(re.findall(r"^- ([A-Z]) \x60([^\x60]+)\x60", text, re.M))
    result = {}
    for number, group, file in re.findall(r"^\| (\d+) \| [^|]+ \| ([A-Z]) \| \x60([^\x60]+\.mov)\x60 \|", text, re.M):
        target = (root / groups[group] / file).resolve()
        if not target.is_relative_to(root.resolve()) or int(number) in result:
            raise ValueError("Check overlay ID and folder")
        result[int(number)] = target
    if not result:
        raise ValueError(f"No sources found in {GUIDE}")
    return result


def probe(file):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,nb_frames,r_frame_rate,pix_fmt,duration",
        "-of", "json", str(file)])
    v = json.loads(out)["streams"][0]
    if v.get("pix_fmt") not in {"rgba", "argb", "bgra", "abgr"}:
        raise ValueError(f"Expected an alpha MOV: {file}")
    return v


def prepare(args, src):
    if not (args.project / "index.html").is_file():
        raise ValueError("--project must point to an existing HyperFrames project")
    if not re.fullmatch(r"[a-zA-Z][\w-]*", args.id, re.ASCII):
        raise ValueError("--id needs a unique, CSS-safe identifier")
    color = args.tint.removeprefix("#").lower() if args.tint else ""
    if color and not re.fullmatch("[a-f0-9]{6}", color):
        raise ValueError("--tint expects #RRGGBB")
    v = probe(src)
    n = int(v["nb_frames"])
    fps = Fraction(v["r_frame_rate"])
    width = args.width
    height = max(1, round(width * v["height"] / v["width"]))
    if width <= 0 or not math.isfinite(args.at) or args.at < 0:
        raise ValueError("Check width and cue")
    cols = max(1, min(n, round(math.sqrt(n * height / width))))
    rows = math.ceil(n / cols)
    if width*cols > 8192 or height*rows > 8192 or width*cols*height*rows > 48_000_000:
        raise ValueError("Use a smaller --width for this source")
    seed = f"ink-v1-{color}-{width}-".encode() + src.read_bytes()
    key = sha256(seed).hexdigest()[:12]
    folder = args.project / "assets" / "motion"
    if not folder.resolve().is_relative_to(args.project.resolve()):
        raise ValueError("The motion directory must be in the chosen project")
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / f"ink-{args.number:02d}-{color or 'native'}-{width}-{key}.png"
    if not out.is_file():
        filters = ["format=rgba"]
        if color:
            # Use the strongest colour channel to retain the source's pencil grain.
            rgb = [int(color[i:i+2],16) / 255 for i in (0,2,4)]
            ch = "g" if args.number in (55,57,58,63) else "r"
            matrix = [f"{a}{b}={k if b==ch else 0:.8f}" for a,k in zip("rgb",rgb) for b in "rgb"]
            filters.append("colorchannelmixer=" + ":".join(matrix) + ":aa=1")
        filters.extend([f"scale={width}:{height}:flags=area","format=rgba",
                        f"tile={cols}x{rows}:color=black@0"])
        data = subprocess.check_output(["ffmpeg","-nostdin","-v","error","-filter_threads","2",
            "-i", str(src), "-an", "-vf", ",".join(filters), "-frames:v","1","-c:v","png","-f","image2pipe","pipe:1"])
        if data[:8] != b"\x89PNG\r\n\x1a\n" or data[25]!=6:
            raise ValueError("Expected an RGBA PNG")
        with out.open("xb") as stream:
            stream.write(data)
    if not out.is_file() or not out.stat().st_size:
        raise ValueError(str(out))
    # The runtime never has to seek a MOV. Use the decoded frame on the original clock.
    ident = args.id
    flip = "transform:scaleX(-1);" if args.flip else ""
    css = f"position:absolute;left:{args.x}px;top:{args.y}px;width:{width}px;height:{height}px;"
    html = (f'<div id="{ident}" style="{css}overflow:hidden;pointer-events:none;opacity:0;{flip}">'
            f'<img id="{ident}-reel" data-layout-allow-overflow src="assets/motion/{out.name}" alt="" '
            f'style="position:absolute;left:0;top:0;width:{cols*width}px;height:{rows*height}px;max-width:none"></div>')
    js = f'''{{
  const at=CUES["{ident}"], target="#{ident}-reel";
  tl.set("#{ident}",{{opacity:1}},at);
  for(let i=0;i<{n};i++){{
    tl.set(target,{{x:-(i%{cols})*{width},y:-Math.floor(i/{cols})*{height}}},at+i*{fps.denominator}/{fps.numerator});
  }}
  tl.set("#{ident}",{{opacity:0}},at+{n*fps.denominator}/{fps.numerator});
}}'''
    print(f"Source {src}\nEnd {args.at+float(n/fps):.6f}s\nHTML\n{html}\nCUES\n{json.dumps({ident:args.at})}\nGSAP\n{js}")


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("number",type=int,nargs="?")
    p.add_argument("--list",action="store_true")
    p.add_argument("--verify",action="store_true")
    p.add_argument("--root",type=Path,default=ROOT)
    p.add_argument("--project",type=Path)
    p.add_argument("--width",type=int,default=160)
    p.add_argument("--tint")
    p.add_argument("--flip",action="store_true")
    p.add_argument("--id")
    p.add_argument("--x",type=int,default=0)
    p.add_argument("--y",type=int,default=0)
    p.add_argument("--at",type=float,default=0)
    a=p.parse_args()
    src=lookup(a.root)
    if a.list or a.verify:
        for idx,file in src.items():
            extra=probe(file)["pix_fmt"] if a.verify else ""
            print(f"{idx:02d} {file} {extra}")
        print(f"{len(src)} MOV")
        return
    if a.number not in src or not a.id or not a.project:
        p.error("Use --list, --verify, or a selected number with --id and --project")
    prepare(a,src[a.number])


if __name__=="__main__":
    main()
