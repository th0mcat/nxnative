import io, sys
p = 'dm/gfx/tools/shader_split.py'; s = open(p).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
rep("VZIP = b'VZIP'   #", "PKFF = b'PK\\xff\\xff'   # Cars 3: Driven to Win's shaders.zip: a count and a hash table before a standard zip, which zipfile reads through its central directory\nVZIP = b'VZIP'   #")
rep("if h not in (ZIP, VZIP): continue", "if h not in (ZIP, VZIP, PKFF): continue")
rep("head[:4] in (ZIP, VZIP) and args[2][0] == ZIP:", "head[:4] in (ZIP, VZIP, PKFF) and args[2][0] == ZIP:")
rep("zip_jobs(starting(ZIP, VZIP))", "zip_jobs(starting(ZIP, VZIP, PKFF))")
rep("'#NXSD@', '#NXSH@')", "'#NXSD@', '#NXSH@', '#LENCTL')")
rep("def pg_shader(d, label):", '''def lenctl_shader(d, label):
    """A shader file of one stage that is a control section and its code area behind 8 bytes (Cars 3: Driven to Win, the .vp / .fp / .cp members of shaders.zip, SDK 0's GLSLC): u32 control length
    (odd: 0x7d1, one more than the section's 0x7d0 bytes), u32 0, the control section (CTL_MAGIC, code length at +0x704) and the code area (GFX_MAGIC), which together are the whole file.
    → [(label, stage, control, code)], or None when the file is not of this layout"""
    if len(d) < 0x714 or d[8:12] != CTL_MAGIC or d[4:8] != bytes(4): return None
    nctl, ncode = struct.unpack_from('<I', d, 0)[0], struct.unpack_from('<I', d, 8 + 0x704)[0]
    if nctl < 0x760 or 8 + nctl + ncode != len(d): return None
    ctl, code = d[8:8 + nctl], d[8 + nctl:]
    st = glslc_stage(ctl, code)
    if not st: return None
    if why := check(label, st, ctl, code): red(f'{label} ({st}): {why}')
    return [(f'{label}#LENCTL', st, ctl, code)]

def pg_shader(d, label):''')
rep("    if shaders := pg_sized_shader(d, label): out.extend(shaders); return\n",
    "    if shaders := pg_sized_shader(d, label): out.extend(shaders); return\n    if shaders := lenctl_shader(d, label): out.extend(shaders); return\n")
open(p, 'w').write(s)
print('patched', p)
