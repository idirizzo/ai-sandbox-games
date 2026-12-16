def do_undo():
    with LOCK:
        if G['snaps']:
            s = G['snaps'].pop()
            G['board'],G['turn'],G['ep'],G['rights'],G['log'] = s['board'],s['turn'],s['ep'],s['rights'],s['log']
