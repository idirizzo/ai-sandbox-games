def _pick_text(obj):
    for k in TEXT_KEYS:
        v = obj.get(k)
        if isinstance(v, str) and v.strip(): return v.strip()
        if isinstance(v, list):
            chunks=[]
            for item in v:
                if isinstance(item,str): chunks.append(item)
                elif isinstance(item,dict):
                    for tk in ("text","content","value"):
                        if isinstance(item.get(tk),str): chunks.append(item[tk]); break
            joined="\n".join(c for c in chunks if c.strip())
            if joined: return joined
    # nested dict fallback (e.g. {"message": {...}})
    for v in obj.values():
        if isinstance(v, dict):
            r=_pick_text(v)...
