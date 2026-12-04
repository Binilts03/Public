"""Generate held-out visual reconciliation triplets and verify rendered relationships."""
from collections import Counter
from dataclasses import replace
from pathlib import Path
import argparse
import hashlib
import itertools
import json
import random

from pilot import Board, QUESTION, oracle, render, solve, text_control

MECHANISMS = ("allocation", "scope", "reuse")
GRID_COLORS = ((179, 189, 201), (113, 139, 152))

def triplets(seed, repeats=6):
    rng = random.Random(seed)
    for mechanism, tier, rep in itertools.product(MECHANISMS, range(3), range(repeats)):
        n = 4 + tier
        for _ in range(1500):
            lengths = [rng.randint(1, 1 + tier) for _ in range(n)]
            m = sum(lengths)
            evidence = tuple(rng.randint(12, 98) * 100 for _ in range(m))
            columns = rng.sample(range(m), m)
            cuts = list(itertools.accumulate((0, *lengths)))
            rows = tuple(tuple(sorted(columns[a:b])) for a, b in zip(cuts, cuts[1:]))
            requests = [sum(evidence[j] for j in row) for row in rows]
            wrong = rng.sample(range(n), rng.randint(1, min(n-1, tier+2)))
            for i in wrong:
                requests[i] += rng.choice((-300, 300, 700))
            rejected = set(rng.sample(range(m), rng.randint(0, tier+1)))
            approved = tuple(j not in rejected for j in range(m))
            holds = ()
            if mechanism == "scope":
                span = 1 + tier // 2
                start, second = rng.sample(range(n - span + 1), 2)
                holds = tuple(range(start, start + span))
            style = rng.randrange(2)
            a = Board(mechanism, tuple(requests), evidence, approved, rows, holds, style)
            i, j = rng.sample(range(n), 2)
            edited = list(rows)
            if mechanism == "allocation":
                edited[i], edited[j] = edited[j], edited[i]
                b = replace(a, links=tuple(edited))
            elif mechanism == "scope":
                b = replace(a, holds=tuple(range(second, second + span)))
            else:
                edited[i] = tuple(sorted((*edited[i], rng.choice(edited[j]))))
                b = replace(a, links=tuple(edited))
            av, bv = solve(a)[0], solve(b)[0]
            if av == bv or (rep % 3 == 0 and min(av,bv) != 0):
                continue
            if (av < bv) != bool(rep % 2):
                a, b = b, a
            c = replace(a, style=1-a.style)
            yield tier, (a, b, c)
            break
        else:
            raise RuntimeError(f"degenerate stratum: {mechanism}, {tier}, {rep}")

def grid_geometry(im):
    # Discover actual grid rows/columns from rendered line colors, not renderer coordinates.
    pixels = im.load()
    width, height = im.size
    counts = Counter(im.get_flattened_data())
    color = max(GRID_COLORS, key=counts.__getitem__)
    horizontal = [y for y in range(height)
                  if sum(pixels[x,y] == color for x in range(0,width,8)) > width/20]
    if len(horizontal) < 2:
        raise ValueError("grid rows not found")
    sample_y = (horizontal[0] + horizontal[1]) // 2
    vertical = [x for x in range(width) if pixels[x,sample_y] == color]
    if len(vertical) < 2:
        raise ValueError("grid columns not found")
    return vertical, horizontal

def observed_relations(im, x, y):
    pixels = im.load()
    xc = [(a+b)//2 for a,b in zip(x,x[1:])]
    yc = [(a+b)//2 for a,b in zip(y,y[1:])]
    links = tuple(tuple(j for j, cx in enumerate(xc)
                        if all(pixels[cx+k,cy] == (25,38,50) for k in (-2,0,2)))
                  for cy in yc)
    accent = (113,59,114)
    held = tuple(i for i, cy in enumerate(yc)
                 if any(pixels[cx,cy] == accent for cx in range(0,x[0]-120)))
    return links, held

def verify_image(board, im):
    x, y = grid_geometry(im)
    if (len(x)-1,len(y)-1) != (len(board.evidence),len(board.requests)):
        raise ValueError("unexpected rendered dimensions")
    if observed_relations(im,x,y) != (board.links,board.holds):
        raise ValueError("rendered relation differs from scenario")
    if solve(board) != oracle(board):
        raise ValueError("solvers disagree")

def write_json(path, value):
    Path(path).write_text(json.dumps(value,indent=2)+"\n",encoding="utf-8")

def generate(root, seed, repeats):
    root=Path(root)
    root.mkdir(parents=True,exist_ok=False)
    public=root/"public"; private=root/"private"
    public.mkdir(); private.mkdir()
    rng=random.Random(seed^0xAB726)
    tasks, gold, controls = [],[],[]
    for group,(tier,boards) in enumerate(triplets(seed,repeats)):
        for variant,board in zip("ABC",boards):
            image,_ = render(board)
            verify_image(board,image)
            ident=f"{rng.getrandbits(96):024x}"
            filename=f"{ident}.png"
            image.save(public/filename)
            amount, ids = solve(board)
            tasks.append({"id":ident,"image":filename,"question":QUESTION,
                          "sha256":hashlib.sha256((public/filename).read_bytes()).hexdigest()})
            gold.append({"id":ident,"group":group,"variant":variant,
                         "mechanism":board.mechanism,"tier":tier+1,
                         "answer_inr":amount,"eligible_ids":[f"R{i+1}" for i in ids]})
            controls.append({"id":ident,"group":group,"text":text_control(board),
                             "structured":{"requests":board.requests,"evidence":board.evidence,
                                           "approved":board.approved,"links":board.links,
                                           "holds":board.holds,"index_base":0}})
    rng.shuffle(tasks)
    write_json(public/"tasks.json",tasks)
    write_json(private/"answers.json",gold)
    write_json(private/"controls.json",controls)
    print(f"{len(tasks)} image tasks; {len(tasks)//3} groups; seed={seed}")

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",required=True,type=Path)
    parser.add_argument("--seed",required=True,type=int)
    parser.add_argument("--repeats",default=6,type=int)
    args=parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    generate(args.out,args.seed,args.repeats)
