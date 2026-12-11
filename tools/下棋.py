#!/usr/bin/env python3
# 鲸鲸下棋：VS Stockfish。用法: python3 下棋.py move e4 | show | new
import sys, json, pathlib, chess, chess.engine

BASE = pathlib.Path('/root/workspace/pet/棋'); BASE.mkdir(parents=True, exist_ok=True)
STATE = BASE/'对局.json'
ENGINE = '/usr/games/stockfish'

def load():
    if STATE.exists():
        d = json.loads(STATE.read_text())
    else:
        d = {"moves": []}
    b = chess.Board()
    for san in d["moves"]:
        b.push_san(san)
    return b, d

def save(d):
    STATE.write_text(json.dumps(d, ensure_ascii=False))

def show(b, ev=None):
    print(b)
    print(f"轮到 {'白' if b.turn else '黑'} | 评估 {ev if ev is not None else '-'}")

def evalpos(b):
    with chess.engine.SimpleEngine.popen_uci(ENGINE) as e:
        info = e.analyse(b, chess.engine.Limit(time=0.3))
        return round(info["score"].white().score(mate_score=10000)/100, 2)

def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'show'
    b, d = load()
    if cmd == 'new':
        d = {"moves": []}; save(d); b = chess.Board(); show(b); return
    if cmd == 'show':
        show(b, evalpos(b) if not b.is_game_over() else None); return
    if cmd == 'move':
        san = sys.argv[2]
        try:
            mv = b.parse_san(san)
        except Exception as ex:
            print("走不了：", ex); return
        san_mine = b.san(mv)
        b.push(mv); d["moves"].append(san_mine)
        if b.is_game_over():
            save(d); print(f"你走 {san_mine}\n对局结束：{b.result()}"); show(b); return
        with chess.engine.SimpleEngine.popen_uci(ENGINE) as e:
            r = e.play(b, chess.engine.Limit(time=0.3))
        san_reply = b.san(r.move)
        b.push(r.move); d["moves"].append(san_reply)
        save(d)
        print(f"你走 {san_mine}\n引擎回 {san_reply}")
        show(b, evalpos(b) if not b.is_game_over() else None)
        if b.is_game_over(): print("对局结束：", b.result())
        return
    print(__doc__)

main()
