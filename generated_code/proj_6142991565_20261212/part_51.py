def state_json():
    st = G
    return {
        'board': st['board'], 'turn': st['turn'], 'rights': st['rights'],
        'log': st['log'], 'legal': [list(p) for p in legal_moves(st)],
        'status': status_of(st), 'last': st.get('last',''),
    }
