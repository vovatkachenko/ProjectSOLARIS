import json
import networkx as nx

def save_graph_to_json(G, positions, node_factions, node_colors, filename='star_map.json'):
    data = {
        'graph': nx.node_link_data(G),  # Стандартний формат для NetworkX → JSON
        'positions': {str(k): v for k, v in positions.items()},
        'node_factions': node_factions,
        'node_colors': node_colors
    }

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
