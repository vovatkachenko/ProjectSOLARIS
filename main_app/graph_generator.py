import networkx as nx
import numpy as np
import random
from scipy.spatial import distance_matrix
from sklearn.cluster import KMeans

from node_attributes import generate_system_name, generate_node_attributes

def generate_star_sector(
    num_clusters,
    nodes_per_cluster,
    cluster_radius,
    cluster_distance,
    max_degree=3,
    intercluster_links=1,
    min_dist=5,
    factions=None,  # Список dict {'name': str, 'max_clusters': int} або list str
):
    G = nx.Graph()
    positions = {}
    cluster_centers = []
    cluster_nodes_list = []
    node_id = 0

    # Якщо factions None або список рядків — приводимо до формату списку словників
    if factions is None:
        factions = [{'name': "Independent", 'max_clusters': num_clusters}]
    elif factions and isinstance(factions[0], str):
        # Вважаємо, що max_clusters = 1 по замовчуванню
        factions = [{'name': f, 'max_clusters': 1} for f in factions]

    # Підрахунок сумарної максимальної кількості кластерів фракцій
    total_max_clusters = sum(f.get('max_clusters', 1) for f in factions)

    # Якщо кластерів більше, ніж total_max_clusters — додамо "Independent"
    if total_max_clusters < num_clusters:
        remaining = num_clusters - total_max_clusters
        # Якщо "Independent" вже є, збільшимо max_clusters, інакше додамо нову
        ind_found = False
        for f in factions:
            if f['name'] == "Independent":
                f['max_clusters'] += remaining
                ind_found = True
                break
        if not ind_found:
            factions.append({'name': "Independent", 'max_clusters': remaining})

    # Формуємо список фракцій на кластери за обмеженнями max_clusters
    cluster_factions = []
    for f in factions:
        cluster_factions.extend([f['name']] * f.get('max_clusters', 1))

    # Якщо надлишок — обрізаємо, якщо нестача — додаємо "Independent"
    if len(cluster_factions) > num_clusters:
        cluster_factions = cluster_factions[:num_clusters]
    elif len(cluster_factions) < num_clusters:
        cluster_factions.extend(["Independent"] * (num_clusters - len(cluster_factions)))

    # Тепер розташування центрів кластерів по колу
    angle_step = 2 * np.pi / num_clusters
    for i in range(num_clusters):
        angle = i * angle_step
        center_x = np.cos(angle) * cluster_distance
        center_y = np.sin(angle) * cluster_distance
        cluster_centers.append((center_x, center_y))
        cluster_nodes = []

        for j in range(nodes_per_cluster):
            while True:
                x = np.random.normal(center_x, cluster_radius)
                y = np.random.normal(center_y, cluster_radius)
                too_close = False
                for n in cluster_nodes:
                    nx_, ny_ = positions[n]
                    dist = np.sqrt((x - nx_) ** 2 + (y - ny_) ** 2)
                    if dist < min_dist:
                        too_close = True
                        break
                if not too_close:
                    break

            system_name = generate_system_name()
            attrs = generate_node_attributes(system_name)

            G.add_node(node_id, pos=(x, y), **attrs)
            positions[node_id] = (x, y)
            cluster_nodes.append(node_id)
            node_id += 1

        cluster_nodes_list.append(cluster_nodes)

    # Присвоюємо фракції кластерам
    for i, cluster_nodes in enumerate(cluster_nodes_list):
        faction_name = cluster_factions[i]
        for node in cluster_nodes:
            G.nodes[node]['faction'] = faction_name

    # Внутрішньокластерні MST + додаткові ребра
    for cluster_nodes in cluster_nodes_list:
        cluster_positions = np.array([positions[n] for n in cluster_nodes])
        dist_mat = distance_matrix(cluster_positions, cluster_positions)
        subG = nx.Graph()
        for n in cluster_nodes:
            subG.add_node(n)
        for i in range(len(cluster_nodes)):
            for j in range(i + 1, len(cluster_nodes)):
                subG.add_edge(cluster_nodes[i], cluster_nodes[j], weight=dist_mat[i, j])
        mst = nx.minimum_spanning_tree(subG)
        for u, v in mst.edges():
            G.add_edge(u, v)

        num_extra_edges = max(1, int(0.05 * len(cluster_nodes)))
        edges_added = 0
        possible_edges = [
            (cluster_nodes[i], cluster_nodes[j])
            for i in range(len(cluster_nodes))
            for j in range(i + 1, len(cluster_nodes))
            if not G.has_edge(cluster_nodes[i], cluster_nodes[j])
        ]
        random.shuffle(possible_edges)
        for u, v in possible_edges:
            if edges_added >= num_extra_edges:
                break
            i_idx = cluster_nodes.index(u)
            j_idx = cluster_nodes.index(v)
            if dist_mat[i_idx, j_idx] < 2 * cluster_radius:
                G.add_edge(u, v)
                edges_added += 1

    # Міжкластерні зв’язки
    for i in range(len(cluster_nodes_list)):
        for _ in range(intercluster_links):
            valid_indices = [j for j in range(len(cluster_nodes_list)) if j != i]
            if not valid_indices:
                continue
            other = random.choice(valid_indices)
            candidates_i = cluster_nodes_list[i]
            candidates_j = cluster_nodes_list[other]
            min_dist_val = float('inf')
            min_dist_pair = None
            for a in candidates_i:
                for b in candidates_j:
                    x1, y1 = positions[a]
                    x2, y2 = positions[b]
                    dist = np.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)
                    if dist < min_dist_val:
                        min_dist_val = dist
                        min_dist_pair = (a, b)
            a, b = min_dist_pair
            if not G.has_edge(a, b):
                G.add_edge(a, b)

    # Обмеження максимальної кількості зв’язків
    for node in list(G.nodes):
        while G.degree[node] > max_degree:
            neighbors = list(G.neighbors(node))
            removable_neighbors = [n for n in neighbors if G.degree[n] > 1]
            if removable_neighbors:
                neighbor_to_remove = random.choice(removable_neighbors)
                G.remove_edge(node, neighbor_to_remove)
            else:
                break

    return G, positions, factions
