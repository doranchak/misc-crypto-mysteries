"""Global stacking order: topological sort of the pairwise layer solution saved by
crane_fold.py (checks it is acyclic and stores 'global_order', bottom -> top as seen
from the side the CP is drawn on). usage: order_check.py state.json"""
import sys, json, networkx as nx
st = json.load(open(sys.argv[1]))
G = nx.DiGraph()
F = len(st['faces']); G.add_nodes_from(range(F))
for k, v in st['order'].items():
    i, j = map(int, k.split(','))
    if v: G.add_edge(j, i)   # j below i
    else: G.add_edge(i, j)
print('acyclic:', nx.is_directed_acyclic_graph(G))
order = list(nx.topological_sort(G))  # bottom -> top
st['global_order'] = order
json.dump(st, open(sys.argv[1], 'w'))
print('bottom..top:', order)
