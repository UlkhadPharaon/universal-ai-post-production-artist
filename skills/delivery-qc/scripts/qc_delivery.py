#!/usr/bin/env python3
# qc_delivery.py -- QC objectif de master avant livraison (ffprobe + ffmpeg, 0 install, 0 VRAM)
# Usage:  python qc_delivery.py <fichier.mp4> [--ref ref.mp4] [--target-lufs -16]
#                                 [--vmaf-model chemin_absolu_vers_vmaf_v1.0.16_3d0h.json] [--vmaf-min 80]
# Sortie: gates de livraison + verdict. Lecture seule sur les sources.
# Piege Windows: ffmpeg coupe les valeurs d'option sur ':' -> le modele VMAF est passe en chemin
# RELATIF (cwd = dossier du modele), jamais en 'C:/...'.
import json, subprocess, sys, argparse, os, re, statistics, tempfile

def run(cmd, cwd=None):
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    return p.returncode, p.stdout, p.stderr

def ffprobe_json(path):
    rc, out, err = run(["ffprobe", "-v", "error", "-show_format", "-show_streams",
                        "-of", "json", path])
    if rc != 0:
        raise RuntimeError("ffprobe a echoue: " + err.strip()[:300])
    return json.loads(out)

def loudnorm_measure(path):
    rc, out, err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path,
                        "-af", "loudnorm=I=-16:TP=-1.5:print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", err, re.S)
    if not m:
        raise RuntimeError("loudnorm: pas de JSON de mesure dans la sortie")
    return json.loads(m.group(0))

def detect_black_freeze(path):
    rc, out, err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path,
                        "-vf", "blackdetect=d=0.1:pix_th=0.10,freezedetect=n=-55dB:d=1",
                        "-an", "-f", "null", "-"])
    fm = re.search(r"frame=\s*(\d+)", err)
    return {"black_at_s": [float(x) for x in re.findall(r"black_start:([\d.]+)", err)],
            "freeze_at_s": [float(x) for x in re.findall(r"freeze_start:([\d.]+)", err)],
            "n_frames": int(fm.group(1)) if fm else 0}

def levels_sample(path, seconds=20):
    def stat(key):
        # metadata=print ... file=- ecrit sur STDOUT : chercher dans stdout ET stderr.
        rc, out, err = run(["ffmpeg", "-hide_banner", "-nostats", "-t", str(seconds), "-i", path,
                            "-vf", "signalstats,metadata=print:key=lavfi.signalstats.%s:file=-" % key,
                            "-f", "null", "-"])
        return [float(x) for x in re.findall(key + r"=([\d.]+)", out + err)]
    yavg, ymax = stat("YAVG"), stat("YMAX")
    return {"YAVG_mean": round(statistics.mean(yavg), 1) if yavg else None,
            "YMAX_max": max(ymax) if ymax else None,
            "samples": len(yavg)}

def vmaf_score(distorted, reference, model_abs, threads=6, scale=None):
    # Netflix doc (models_v1.md): [distorted] en entree main, [reference] en entree de
    # reference, les DEUX ramenes a la meme resolution d'affichage. Sans scale commun,
    # ffmpeg echoue sur "Error reinitializing filters!" (tailles differentes).
    # Piege Windows: ffmpeg coupe les valeurs d'option sur ':' -> le fichier de log est
    # un nom RELATIF ecrit dans le dossier du modele, puis supprime.
    model_dir = os.path.dirname(os.path.abspath(model_abs)) or "."
    model_file = os.path.basename(model_abs)
    if scale is None:
        # defaut: mesurer a la resolution de la reference (le master = resolution d'affichage)
        rv = next(s for s in ffprobe_json(reference)["streams"] if s.get("codec_type") == "video")
        scale = (rv.get("width"), rv.get("height"))
    w, h = scale
    log_rel = "_qc_vmaf_log.json"
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", distorted, "-i", reference,
           "-lavfi", "[0:v]scale=%d:%d:flags=lanczos,setpts=PTS-STARTPTS[d];"
                     "[1:v]scale=%d:%d:flags=lanczos,setpts=PTS-STARTPTS[r];"
                     "[d][r]libvmaf=model=path=%s:n_threads=%d:log_fmt=json:log_path=%s"
                     % (w, h, w, h, model_file, threads, log_rel),
           "-f", "null", "-"]
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=model_dir)
    m = re.search(r"VMAF score: ([\d.]+)", p.stderr)
    score = float(m.group(1)) if m else None
    detail = p.stderr.strip()[-160:]
    try:
        os.remove(os.path.join(model_dir, log_rel))
    except OSError:
        pass
    return score, detail

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--ref", help="fichier de reference (master) pour la mesure VMAF")
    ap.add_argument("--target-lufs", default="-16")
    ap.add_argument("--vmaf-model", help="chemin ABSOLU vers un modele vmaf_v1.0.16*.json")
    ap.add_argument("--vmaf-scale", help="resolution de mesure LxH (defaut: celle de --ref)")
    ap.add_argument("--vmaf-min", default="80")
    ap.add_argument("--json-out", help="ecrit le rapport JSON ici (defaut: <fichier>.qc.json)")
    args = ap.parse_args()

    probe = ffprobe_json(args.file)
    v = next(s for s in probe["streams"] if s.get("codec_type") == "video")
    a = next((s for s in probe["streams"] if s.get("codec_type") == "audio"), None)
    fmt = probe["format"]

    rep = {"file": args.file,
           "container": {"duration_s": round(float(fmt.get("duration", 0)), 3),
                         "size_MB": round(int(fmt.get("size", 0)) / 1e6, 2),
                         "bitrate_kbps": round(int(fmt.get("bit_rate", 0)) / 1000)},
           "video": {"codec": "%s/%s" % (v.get("codec_name"), v.get("profile")),
                     "raster": "%sx%s" % (v.get("width"), v.get("height")),
                     "fps": v.get("r_frame_rate"), "pix_fmt": v.get("pix_fmt"),
                     "color_range": v.get("color_range"), "color_space": v.get("color_space"),
                     "color_primaries": v.get("color_primaries"), "color_transfer": v.get("color_transfer")},
           "audio": ({"codec": a.get("codec_name"), "rate": a.get("sample_rate"),
                      "channels": a.get("channels")} if a else None)}

    print("== " + args.file)
    print("   container : " + json.dumps(rep["container"], ensure_ascii=False))
    print("   video     : " + json.dumps(rep["video"], ensure_ascii=False))
    print("   audio     : " + json.dumps(rep["audio"], ensure_ascii=False))

    aud = loudnorm_measure(args.file)
    rep["loudness"] = {k: aud.get(k) for k in ("input_i", "input_tp", "input_lra", "input_thresh")}
    print("   loudness  : I=%s LUFS  TP=%s dBTP  LRA=%s LU"
          % (rep["loudness"]["input_i"], rep["loudness"]["input_tp"], rep["loudness"]["input_lra"]))

    det = detect_black_freeze(args.file)
    rep["detect"] = det
    print("   black/freeze : black=%s freeze=%s frames=%d"
          % (det["black_at_s"][:5], det["freeze_at_s"][:5], det["n_frames"]))

    lv = levels_sample(args.file)
    rep["levels"] = lv
    print("   niveaux   : " + json.dumps(lv, ensure_ascii=False))

    if args.ref and args.vmaf_model:
        scale = tuple(int(x) for x in args.vmaf_scale.lower().split("x")) if args.vmaf_scale else None
        score, detail = vmaf_score(args.file, args.ref, args.vmaf_model, scale=scale)
        rep["vmaf"] = {"model": os.path.basename(args.vmaf_model), "score": score,
                       "measure_at": "%dx%d" % (scale if scale else (0, 0)) if scale else None}
        print("   VMAF      : %s (modele %s)%s"
              % (score, os.path.basename(args.vmaf_model), "" if score is not None else " -> " + detail))

    # ---- gates de livraison ----
    gates = []
    gates.append(("matrice HD = bt709",
                  v.get("color_space") in ("bt709", "unknown"),
                  "color_space=%s (bt470bg = matrice SD sur du contenu HD => derive de teinte en lecture)"
                  % v.get("color_space")))
    gates.append(("range limited (tv) attendu",
                  v.get("color_range") in ("tv", "limited"),
                  "color_range=%s (pc = full-range : a confirmer selon la plateforme)" % v.get("color_range")))
    gates.append(("loudness cible",
                  abs(float(aud["input_i"]) - float(args.target_lufs)) <= 1.0,
                  "%s LUFS vs cible %s (YouTube -14 / podcast -16 / EBU R128 -23)"
                  % (aud["input_i"], args.target_lufs)))
    gates.append(("true peak <= -1.0 dBTP", float(aud["input_tp"]) <= -1.0, "%s dBTP" % aud["input_tp"]))
    gates.append(("pas de frame noire / gel",
                  len(det["black_at_s"]) == 0 and len(det["freeze_at_s"]) == 0,
                  "black=%s freeze=%s" % (det["black_at_s"], det["freeze_at_s"])))
    if rep.get("vmaf", {}).get("score") is not None:
        gates.append(("VMAF >= %s" % args.vmaf_min,
                      rep["vmaf"]["score"] >= float(args.vmaf_min),
                      "%s (modele %s)" % (rep["vmaf"]["score"], rep["vmaf"]["model"])))

    print("   --- gates ---")
    ok = True
    for name, passed, detail in gates:
        print("   [%s] %s : %s" % ("OK" if passed else "ALERTE", name, detail))
        ok = ok and passed
    rep["gates"] = [{"gate": n, "passed": p, "detail": d} for n, p, d in gates]
    rep["verdict"] = "LIVRAISON OK" if ok else "A CORRIGER AVANT LIVRAISON"
    print("   VERDICT   : " + rep["verdict"])

    out = args.json_out or (args.file + ".qc.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=2)
    print("   rapport   : " + out)
    return 0 if ok else 2

if __name__ == "__main__":
    sys.exit(main())