LOCK = threading.Lock()
G = {}  # global dict

def new_game():
    G.clear(); G.update({
      'board': start_board(), 'turn':'w', 'ep':-1,
      'rights':{'w':'KQ','b':'KQ'}, 'log':[], 'snaps':[], 'status':'', 'last':''})
