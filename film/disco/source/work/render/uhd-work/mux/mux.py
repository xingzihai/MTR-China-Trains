#!/usr/bin/env python3
"""Mux already-injected 3840x2160p60 HEVC, 48 kHz 24-bit stereo ALAC and chapters.
Requires FFmpeg/ffprobe 6.1. Designed for non-reordered video and a BT.2020 D65
1000-nit HDR10 base (0.0001-nit min), carrying one profile 8.1 RPU per frame.
No colour transformation, RPU generation, audio resampling or video re-encoding.
"""
import argparse
from fractions import Fraction
import json
import os
from pathlib import Path
from struct import pack, unpack_from
import subprocess as sp
import tempfile

def require(condition, error):
    if not condition:
        raise ValueError(error)

def probe(path, *args):
    return json.loads(sp.check_output(["ffprobe", "-v", "error", "-threads", "1", *args, "-of", "json", str(path)]))

def box(tag, payload):
    return pack(">I4s", len(payload) + 8, tag) + payload

def boxes(buf, start=0):
    while start < len(buf):
        size, tag = unpack_from(">I4s", buf, start)
        require(8 <= size <= len(buf)-start, "Unexpected box size in moov")
        yield tag, buf[start+8:start+size]
        start += size

def patch_header(path, level, cll, fall):
    # The reserved 'free' bytes let us grow ftyp/moov without rewriting media
    # or changing *any* absolute audio/video/chapter offset in stco and co64.
    dv = bytes([1,0,8 << 1 | level >> 5,(level & 31) << 3 | 0b101,1 << 4]) + bytes(19)
    md = pack(">8H2I",8500,39850,6550,2300,35400,14600,15635,16450,10000000,1)
    light = pack(">HH",cll,fall)
    expected = {b"dvvC":dv,b"mdcv":md,b"clli":light}
    video_count = 0
    def rebuild(tag, data):
        nonlocal video_count
        if tag==b"hvc1":
            video_count += 1
            children = list(boxes(data,78))
            group = dict(children)
            require(b"hvcC" in group, "Missing HEVC configuration")
            require(group.get(b"colr",b"")[:11]==b"nclx"+pack(">HHHB",9,16,9,0), "Expected limited-range BT.2020 PQ")
            require(b"dvcC" not in group, "Unexpected non-profile-8 configuration")
            for t,v in expected.items():
                require(t not in group or group[t]==v, f"Conflicting {t!r} metadata")
            out=data[:78]
            for t,v in children:
                if t in expected:
                    continue
                out += box(t,v)
                if t==b"hvcC":
                    out+=box(b"dvvC",dv)
                elif t==b"colr":
                    out+=box(b"mdcv",md)+box(b"clli",light)
            data=out
        elif tag in [b"moov",b"trak",b"mdia",b"minf",b"stbl",b"stsd"]:
            offset=8 if tag==b"stsd" else 0
            data=data[:offset]+b"".join(rebuild(t,v) for t,v in boxes(data,offset))
        return box(tag,data)
    with open(path,"r+b") as f:
        def read_header(expected_tag):
            size,t=unpack_from(">I4s",f.read(8))
            require(t==expected_tag and 8<=size<=16*1024*1024, f"Expected {expected_tag!r} before mdat")
            return size-8
        ftyp=f.read(read_header(b"ftyp"))
        moov=f.read(read_header(b"moov"))
        space=read_header(b"free")
        end=f.tell()+space
        if b"dby1" not in ftyp[8:]:
            ftyp+=b"dby1"
        header=box(b"ftyp",ftyp)+rebuild(b"moov",moov)
        require(video_count==1 and end-len(header)>=8,"No room for header, or not a single hvc1 stream")
        f.seek(0)
        f.write(header+box(b"free",bytes(end-len(header)-8)))
        require(f.tell()==end,"Offset mismatch")

def chapters(path):
    return [(int(c["start"])*Fraction(c["time_base"]),int(c["end"])*Fraction(c["time_base"]),c["tags"]["title"])
            for c in probe(path,"-show_chapters")["chapters"]]

def validate(path,args):
    streams=probe(path,"-show_streams")["streams"]
    v,a=streams[:2]
    def check(s,**kw):
        for k,wanted in kw.items():
            require(s.get(k)==wanted,f"{k}: expected {wanted}, got {s.get(k)}")
    check(v,codec_name="hevc",codec_tag_string="hvc1",profile="Main 10",pix_fmt="yuv420p10le",width=3840,height=2160,
          r_frame_rate="60/1",avg_frame_rate="60/1",has_b_frames=0,color_primaries="bt2020",
          color_transfer="smpte2084",color_space="bt2020nc",color_range="tv",start_pts=0)
    n=int(v["nb_frames"])
    check(a,codec_name="alac",channels=2,sample_rate="48000",bits_per_raw_sample="24",start_pts=0)
    duration=Fraction(n,60)
    for stream in [a,v]:
        require(int(stream["duration_ts"])*Fraction(stream["time_base"])==duration, "Audio/video duration mismatch")
    config=next(x for x in v["side_data_list"] if x["side_data_type"]=="DOVI configuration record")
    check(config,dv_profile=8,dv_level=args.level,rpu_present_flag=1,el_present_flag=0,bl_present_flag=1,dv_bl_signal_compatibility_id=1)
    cc=chapters(path)
    require(cc==chapters(args.chapters) and cc and cc[-1][1]==duration,"Chapters or programme end changed")
    first=probe(path,"-select_streams","v:0","-read_intervals","%+#1","-show_frames")["frames"][0]
    side={e["side_data_type"]:e for e in first.get("side_data_list",[])}
    require("Dolby Vision RPU Data" in side and "Dolby Vision Metadata" in side,"Missing or invalid RPU")
    if "Content light level metadata" in side:
        check(side["Content light level metadata"],max_content=args.max_cll,max_average=args.max_fall)
    if "Mastering display metadata" in side:
        md=side["Mastering display metadata"]
        for k,value in dict(red_x=35400,red_y=14600,green_x=8500,green_y=39850,blue_x=6550,blue_y=2300,white_point_x=15635,white_point_y=16450,max_luminance=10000000,min_luminance=1).items():
            require(Fraction(md[k])==Fraction(value,10000 if "luminance" in k else 50000),f"Mastering metadata mismatch: {k}")
    packets=probe(path,"-select_streams","v:0","-show_packets","-show_entries","packet=pos,size,pts,dts,duration")["packets"]
    require(len(packets)==n,"Packet count mismatch")
    with open(path,"rb") as f:
        for frame,p in enumerate(packets):
            check(p,pts=frame*1000,dts=frame*1000,duration=1000)
            pos=int(p["pos"])
            end=pos+int(p["size"])
            rpus=0
            while pos<end:
                f.seek(pos)
                length,header=unpack_from(">IB",f.read(5))
                require(length>=2 and pos+4+length<=end,"Invalid HEVC NAL")
                rpus+=((header>>1)&63)==62
                pos+=4+length
            require(rpus==1,f"Frame {frame} has {rpus} RPUs")
    print(f"Verified {n} frames at 60p UHD, {n} RPUs, DV 8.1 L{args.level}, {len(cc)} chapters, 24-bit 48 kHz ALAC, duration {float(duration):.6f}s")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for x in ["video","audio","chapters","output"]:
        p.add_argument(x,type=Path)
    p.add_argument("--max-cll",required=True,type=int)
    p.add_argument("--max-fall",required=True,type=int)
    p.add_argument("--level",type=int,choices=[9,10],default=9)
    p.add_argument("--title")
    p.add_argument("--artist")
    p.add_argument("--replace",action="store_true")
    args=p.parse_args()
    require(not args.output.exists() or args.replace,"Output exists, use --replace to replace it")
    require(0<=args.max_fall<=args.max_cll<=65535,"Check light levels")
    with tempfile.TemporaryDirectory(dir=args.output.parent,prefix=".mux-") as folder:
        tmp=Path(folder)/"film.mp4"
        cmd=["ffmpeg","-nostdin","-v","error","-framerate","60","-f","hevc","-i",args.video,
             "-i",args.audio,"-f","ffmetadata","-i",args.chapters,
             "-map","0:v:0","-map","1:a:0","-map_metadata","2","-map_chapters","2","-c","copy",
             "-bsf:v","setts=pts=N*1000:dts=N*1000:duration=1000:time_base=1/60000","-tag:v","hvc1",
             "-video_track_timescale","60000","-movie_timescale","60000","-strict","unofficial",
             "-movflags","+write_colr","-moov_size","1048576","-brand","mp42"]
        for field in ["title","artist"]:
            if getattr(args,field):
                cmd+=["-metadata",field+"="+getattr(args,field)]
        sp.run(cmd+[tmp],check=True)
        patch_header(tmp,args.level,args.max_cll,args.max_fall)
        validate(tmp,args)
        os.replace(tmp,args.output)

if __name__=="__main__":
    main()
