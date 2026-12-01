"""Schema-less reader/writer for Premiere's text blobs (captions FormattedTextData, graphic text StartKeyframeValue).

Blob layout: u32 size (= len - 12), u32 0, u32 magic 0x11223344, then a standard FlatBuffer (root uoffset first).

Reading: tables are decoded by their vtables. Each field's type is guessed:
  - 'str'   : uoffset to a NUL-terminated utf-8 string
  - 'tab'   : uoffset to a table (soffset -> valid vtable)
  - 'vec'   : uoffset to a vector; elements are offsets to tables/strings when they all validate, otherwise
              raw bytes (kept verbatim)
  - 'raw'   : inline scalar/struct bytes (size = gap to the next field)
A path-wide schema can be learnt from many blobs (learn()) so that ambiguous fields get a consistent type.

Writing: a FlatBuffers-style back-to-front builder re-serialises the tree; every field keeps its slot index,
inline bytes keep their size and natural alignment.
"""
import struct

MAGIC = 0x11223344
HDR = 12

class Raw:
    __slots__ = ('b',)
    def __init__(self, b): self.b = bytes(b)
    def __repr__(self): return f'Raw({self.b.hex()})'
    def __eq__(self, o): return isinstance(o, Raw) and o.b == self.b

class Str:
    __slots__ = ('s',)
    def __init__(self, s): self.s = s
    def __repr__(self): return f'Str({self.s!r})'
    def __eq__(self, o): return isinstance(o, Str) and o.s == self.s

class Vec:
    __slots__ = ('kind', 'items', 'raw', 'esize')
    def __init__(self, kind, items=None, raw=b'', esize=0):
        self.kind = kind; self.items = items or []; self.raw = raw; self.esize = esize
    def __repr__(self): return f'Vec({self.kind}, {self.items if self.kind != "raw" else self.raw.hex()})'

class Table:
    __slots__ = ('fields', 'tsize')
    def __init__(self, fields=None, tsize=0): self.fields = fields or {}; self.tsize = tsize
    def __repr__(self): return f'Table({self.fields})'

# ---------------------------------------------------------------- reading
class Reader:
    def __init__(self, blob, schema=None):
        size, zero, magic = struct.unpack_from('<III', blob, 0)
        assert magic == MAGIC, hex(magic)
        self.b = blob[HDR:]
        self.schema = schema or {}

    def u32(self, p): return struct.unpack_from('<I', self.b, p)[0]
    def i32(self, p): return struct.unpack_from('<i', self.b, p)[0]
    def u16(self, p): return struct.unpack_from('<H', self.b, p)[0]

    def is_str(self, p):
        if p < 0 or p + 4 > len(self.b): return False
        n = self.u32(p)
        if n > 4000 or p + 4 + n >= len(self.b) or self.b[p + 4 + n] != 0: return False
        try: s = self.b[p + 4:p + 4 + n].decode('utf-8')
        except UnicodeDecodeError: return False
        return all(c.isprintable() or c in '\r\n\t' for c in s)

    def is_table(self, p):
        if p < 0 or p + 4 > len(self.b) or p % 2: return False
        vt = p - self.i32(p)
        if vt < 0 or vt + 4 > len(self.b) or vt % 2: return False
        vs, ts = self.u16(vt), self.u16(vt + 2)
        if vs < 4 or vs % 2 or vt + vs > len(self.b) or ts < 4 or p + ts > len(self.b): return False
        for k in range((vs - 4) // 2):
            o = self.u16(vt + 4 + 2 * k)
            if o and (o < 4 or o >= ts): return False
        return True

    def is_vec(self, p):
        if p < 0 or p + 4 > len(self.b) or p % 4: return False
        n = self.u32(p)
        return n <= 4000 and p + 4 + n <= len(self.b)

    def fields_layout(self, p):
        vt = p - self.i32(p)
        vs, ts = self.u16(vt), self.u16(vt + 2)
        slots = {}
        for k in range((vs - 4) // 2):
            o = self.u16(vt + 4 + 2 * k)
            if o: slots[k] = o
        offs = sorted(set(slots.values()))
        size = {}
        for i, o in enumerate(offs):
            size[o] = (offs[i + 1] if i + 1 < len(offs) else ts) - o
        return slots, size, ts

    def read_table(self, p, path=()):
        slots, size, ts = self.fields_layout(p)
        t = Table(tsize=ts)
        for k, o in slots.items():
            fp = p + o
            gap = size[o]
            kind = self.schema.get(path + (k,))
            t.fields[k] = self.read_field(fp, gap, path + (k,), kind)
        return t

    def guess(self, fp, gap):
        if gap < 4 or fp % 4: return 'raw'
        v = self.u32(fp)
        if v == 0 or v % 2: return 'raw'
        tgt = fp + v
        if tgt >= len(self.b): return 'raw'
        if self.is_str(tgt) and self.u32(tgt) > 0: return 'str'
        if self.is_table(tgt): return 'tab'
        if self.is_vec(tgt): return 'vec'
        return 'raw'

    def read_field(self, fp, gap, path, kind=None):
        kind = kind or self.guess(fp, gap)
        if kind == 'raw':
            n = min(gap, 8)
            # natural sizes 1,2,4,8: trim padding by alignment
            for s in (8, 4, 2, 1):
                if s <= gap and fp % s == 0: n = s; break
            if gap >= 8 and fp % 8 != 0: n = 4 if fp % 4 == 0 else n
            return Raw(self.b[fp:fp + min(n, gap)])
        tgt = fp + self.u32(fp)
        if kind == 'str':
            n = self.u32(tgt); return Str(self.b[tgt + 4:tgt + 4 + n].decode('utf-8'))
        if kind == 'tab':
            return self.read_table(tgt, path)
        if kind == 'vec':
            n = self.u32(tgt)
            elems = [tgt + 4 + 4 * i for i in range(n)]
            ek = self.schema.get(path + ('*',))
            if ek is None:
                if n and all(e + 4 <= len(self.b) and self.is_table(e + self.u32(e)) for e in elems): ek = 'tab'
                elif n and all(e + 4 <= len(self.b) and self.is_str(e + self.u32(e)) for e in elems): ek = 'str'
                else: ek = 'raw'
            if ek == 'tab':
                return Vec('tab', [self.read_table(e + self.u32(e), path + ('*',)) for e in elems])
            if ek == 'str':
                return Vec('str', [Str(self.b[e + self.u32(e) + 4:e + self.u32(e) + 4 + self.u32(e + self.u32(e))].decode('utf-8')) for e in elems])
            # raw vector: element size unknown; keep n and the bytes up to the next object guess (4*n default)
            es = self.schema.get(path + ('esize',), 4)
            return Vec('raw', raw=self.b[tgt + 4:tgt + 4 + es * n], esize=es)
        raise ValueError(kind)

    def root(self):
        return self.read_table(self.u32(0), ())

def parse(blob, schema=None):
    return Reader(blob, schema).root()

# ---------------------------------------------------------------- writing
class Builder:
    """Back-to-front builder (like flatbuffers.Builder)."""
    def __init__(self):
        self.buf = bytearray()   # grows at the front; 'head' = len(buf)
        self.minalign = 1
    def off(self): return len(self.buf)        # offset from the end
    def pad(self, n): self.buf[0:0] = b'\0' * n
    def prep(self, size, extra=0):
        self.minalign = max(self.minalign, size)
        align = (-(len(self.buf) + extra)) % size
        self.pad(align)
    def prepend(self, b): self.buf[0:0] = b
    def string(self, s):
        e = s.encode('utf-8')
        self.prep(4, len(e) + 1)
        self.prepend(e + b'\0')
        self.prepend(struct.pack('<I', len(e)))
        return self.off()
    def uoffset_bytes(self, target):
        # value written at the current head (after alignment): distance from that position to target
        self.prep(4)
        return struct.pack('<I', self.off() + 4 - target)
    def vector_offsets(self, targets):
        self.prep(4, 4 * len(targets))
        for t in reversed(targets):
            self.prep(4)
            self.prepend(struct.pack('<I', self.off() + 4 - t))
        self.prepend(struct.pack('<I', len(targets)))
        return self.off()
    def vector_raw(self, raw, n, esize):
        self.prep(4, len(raw))
        self.prep(max(esize, 1), len(raw))
        self.prepend(raw)
        self.prep(4)
        self.prepend(struct.pack('<I', n))
        return self.off()

    def table(self, t):
        # children first
        child = {}
        for k, v in t.fields.items():
            if isinstance(v, Str): child[k] = self.string(v.s)
            elif isinstance(v, Table): child[k] = self.table(v)
            elif isinstance(v, Vec):
                if v.kind == 'tab': child[k] = self.vector_offsets([self.table(x) for x in v.items])
                elif v.kind == 'str': child[k] = self.vector_offsets([self.string(x.s) for x in v.items])
                else: child[k] = self.vector_raw(v.raw, len(v.raw) // max(v.esize, 1), v.esize)
        # fields: larger first for compact alignment
        order = sorted(t.fields.items(), key=lambda kv: -(len(kv[1].b) if isinstance(kv[1], Raw) else 4))
        self.prep(4)
        start = self.off()
        pos = {}
        for k, v in order:
            if isinstance(v, Raw):
                self.prep(len(v.b))
                self.prepend(v.b)
            else:
                self.prep(4)
                self.prepend(struct.pack('<I', self.off() + 4 - child[k]))
            pos[k] = self.off()
        self.prep(4)
        self.prepend(b'\0\0\0\0')               # soffset placeholder
        tpos = self.off()
        tsize = tpos - start
        nslots = (max(t.fields) + 1) if t.fields else 0
        vt = struct.pack('<HH', 4 + 2 * nslots, tsize)
        for k in range(nslots):
            vt += struct.pack('<H', (tpos - pos[k]) if k in pos else 0)
        self.prepend(vt)
        vtpos = self.off()
        # soffset = table_pos - vtable_pos (vtable before table => positive)
        idx = len(self.buf) - tpos
        struct.pack_into('<i', self.buf, idx, vtpos - tpos)
        return tpos

    def finish(self, root):
        self.prep(max(self.minalign, 4), 4)
        self.prepend(struct.pack('<I', self.off() + 4 - root))
        return bytes(self.buf)

def build(root_table):
    b = Builder()
    r = b.table(root_table)
    fbuf = b.finish(r)
    return struct.pack('<III', len(fbuf), 0, MAGIC) + fbuf

# ---------------------------------------------------------------- utils
def walk(t, path=()):
    """yield (path, value) for every field."""
    for k, v in t.fields.items():
        p = path + (k,)
        yield p, v
        if isinstance(v, Table): yield from walk(v, p)
        elif isinstance(v, Vec) and v.kind == 'tab':
            for i, x in enumerate(v.items): yield from walk(x, p + (i,))

def show(t, ind=0, out=None):
    out = out if out is not None else []
    for k in sorted(t.fields):
        v = t.fields[k]
        if isinstance(v, Table):
            out.append(' ' * ind + f'[{k}] table'); show(v, ind + 2, out)
        elif isinstance(v, Vec) and v.kind == 'tab':
            out.append(' ' * ind + f'[{k}] vector of {len(v.items)} tables')
            for i, x in enumerate(v.items):
                out.append(' ' * (ind + 2) + f'#{i}'); show(x, ind + 4, out)
        elif isinstance(v, Raw):
            b = v.b
            extra = ''
            if len(b) == 4: extra = f' i={struct.unpack("<i", b)[0]} f={struct.unpack("<f", b)[0]:.6g}'
            elif len(b) == 8: extra = f' d={struct.unpack("<d", b)[0]:.6g} q={struct.unpack("<q", b)[0]}'
            elif len(b) == 2: extra = f' h={struct.unpack("<h", b)[0]}'
            elif len(b) == 1: extra = f' b={b[0]}'
            out.append(' ' * ind + f'[{k}] raw {b.hex()}{extra}')
        else:
            out.append(' ' * ind + f'[{k}] {v!r}')
    return out

def equal(a, b):
    if type(a) != type(b): return False
    if isinstance(a, Table):
        return a.fields.keys() == b.fields.keys() and all(equal(a.fields[k], b.fields[k]) for k in a.fields)
    if isinstance(a, Vec):
        if a.kind != b.kind: return False
        if a.kind == 'raw': return a.raw == b.raw
        return len(a.items) == len(b.items) and all(equal(x, y) for x, y in zip(a.items, b.items))
    return a == b

if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    for f in sys.argv[1:]:
        blob = open(f, 'rb').read()
        t = parse(blob)
        print('==', f, len(blob))
        print('\n'.join(show(t)))
        rb = build(t)
        t2 = parse(rb)
        print('-- rebuilt len', len(rb), 'tree-equal', equal(t, t2), 'bytes-equal', rb == blob)
