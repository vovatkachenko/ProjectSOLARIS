import plotly.graph_objects as go
from scipy.spatial import ConvexHull
import numpy as np


# Допоміжна функція конвертації HEX у rgba
def hex_to_rgba(hex_color, alpha=1.0):
    hex_color = hex_color.lstrip('#')
    lv = len(hex_color)
    try:
        rgb = tuple(int(hex_color[i:i + lv // 3], 16) for i in range(0, lv, lv // 3))
    except Exception:
        # У випадку некоректного кольору повертаємо сірий
        return f'rgba(136, 136, 136, {alpha})'
    return f'rgba({rgb[0]}, {rgb[1]}, {rgb[2]}, {alpha})'


def create_star_sector_figure(G, positions, factions, faction_colors, node_colors=None):
    """
    Побудова фігури сектору.
    Параметри:
      - G: networkx.Graph з атрибутом 'faction' для вузлів
      - positions: словник node -> (x, y)
      - factions: список — може бути списком імен фракцій (['A','B',...])
                  або списком dict {'name':..., 'max_clusters':...}
      - faction_colors: dict mapping faction_name -> hex color
      - node_colors: опціонально — список кольорів для вузлів у порядку G.nodes()
    """
    default_color = '#888888'

    # Якщо node_colors не передано — будуємо за атрибутами вузлів
    if node_colors is None:
        node_colors = [faction_colors.get(G.nodes[node].get('faction'), default_color) for node in G.nodes()]

    x_nodes = [positions[k][0] for k in G.nodes()]
    y_nodes = [positions[k][1] for k in G.nodes()]

    hover_texts = []
    for node in G.nodes():
        population = G.nodes[node].get('population')
        if isinstance(population, (int, float)):
            population_str = f"{population:,}"
        else:
            population_str = "N/A"

        hover_text = (
            f"<b>{G.nodes[node].get('name', 'Unknown')}</b><br>"
            f"Faction: {G.nodes[node].get('faction', 'N/A')}<br>"
            f"Population: {population_str}<br>"
            #f"Tech level: {G.nodes[node].get('tech_level', 'N/A')}<br>"
            #f"Infrastructure: {G.nodes[node].get('infrastructure', 'N/A')}<br>"
            f"Station: {'Yes' if G.nodes[node].get('has_station', False) else 'No'}<br>"
            #f"Resources: {', '.join(G.nodes[node].get('resources', []))}<br>"
            f"Planet: {'Yes' if G.nodes[node].get('has_planet', False) else 'No'}<br>"
            #f"Moons: {G.nodes[node].get('moons', 0)}"
            f"Megastructure: {G.nodes[node].get('megastructure', 'None')}"
        )
        hover_texts.append(hover_text)

    labels = [G.nodes[k].get('name', '') for k in G.nodes()]

    # Ребра графа
    edge_x = []
    edge_y = []
    for edge in G.edges():
        x0, y0 = positions[edge[0]]
        x1, y1 = positions[edge[1]]
        edge_x += [x0, x1, None]
        edge_y += [y0, y1, None]

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        line=dict(width=0.5, color='red'),
        hoverinfo='none',
        mode='lines',
        name='Gates'
    )

    # Ноди
    node_trace = go.Scatter(
        x=x_nodes,
        y=y_nodes,
        mode='markers+text',
        text=labels,
        hovertext=hover_texts,
        hoverinfo="text",
        textposition="top center",
        name='Star Systems',
        marker=dict(
            showscale=False,
            color=node_colors,
            size=7,
            line_width=2,
            opacity=1.0
        ),
        selected=dict(
            marker=dict(opacity=1.0)
        ),
        unselected=dict(
            marker=dict(opacity=0.3)
        ),
    )

    # Території фракцій (багатокутники)
    territory_traces = []

    # Нормалізуємо формат factions: дозволяємо список dict або список рядків
    faction_names_list = []
    if not factions:
        faction_names_list = []
    else:
        # Якщо список елементів - словники з 'name' або рядки
        for f in factions:
            if isinstance(f, dict):
                name = f.get('name')
                if name:
                    faction_names_list.append(name)
            elif isinstance(f, str):
                faction_names_list.append(f)
            else:
                # ігноруємо невідомі формати
                continue

    # Якщо G.nodes мають рядкові імена фракцій, беремо саме їх перелік (fallback)
    if not faction_names_list:
        seen = []
        for n in G.nodes():
            fn = G.nodes[n].get('faction')
            if fn and fn not in seen:
                seen.append(fn)
        faction_names_list = seen

    for faction_name in faction_names_list:
        # збираємо вузли цієї фракції
        nodes = [n for n in G.nodes() if G.nodes[n].get('faction') == faction_name]
        if not nodes:
            continue

        # збираємо координати
        points = np.array([positions[n] for n in nodes])
        # Перевіряємо, чи є сенс будувати оболонку
        if points.shape[0] >= 3:
            # Перевірка на виродженість (усі точки на одній прямій)
            try:
                if np.linalg.matrix_rank(points - points[0]) >= 2:
                    hull = ConvexHull(points)
                    hull_points = points[hull.vertices]
                    hull_points = np.vstack([hull_points, hull_points[0]])
                    color = faction_colors.get(faction_name, default_color)
                    territory_trace = go.Scatter(
                        x=hull_points[:, 0],
                        y=hull_points[:, 1],
                        fill="toself",
                        mode="lines",
                        line=dict(width=0.5, color=color),
                        fillcolor=hex_to_rgba(color, 0.25),
                        hoverinfo='skip',
                        name=faction_name
                    )
                    territory_traces.append(territory_trace)
            except Exception:
                # Якщо виникла помилка при ConvexHull — ігноруємо цю фракцію, щоб не ламати рендер
                continue
        else:
            # Якщо менше 3 точок — пропускаємо
            continue

    fig = go.Figure(
        data=territory_traces + [edge_trace, node_trace],
        layout=go.Layout(
            title='SECTOR MAP',
            title_x=0.5,
            paper_bgcolor='black',
            plot_bgcolor='black',
            font=dict(color='#c7c7c7', family='Arial, sans-serif'),
            xaxis=dict(showgrid=False, zeroline=False, visible=False),
            yaxis=dict(showgrid=False, zeroline=False, visible=False),
            margin=dict(t=40, b=0, l=0, r=0),

            legend=dict(
                title="",
                title_font=dict(size=16, color='white', family='Orbitron, sans-serif'),
                font=dict(family='Orbitron, sans-serif', size=14, color='white'),
                bgcolor='rgba(18, 18, 18, 0.85)',         # напівпрозорий темний фон
                bordercolor='rgba(0, 212, 255, 0.7)',      # блакитна рамка
                borderwidth=1,
                x=0.01,
                y=0.99,
                xanchor='left',
                yanchor='top',
                orientation='v',                          # вертикальна легенда
                itemclick='toggleothers',
                itemdoubleclick='toggle',
                traceorder='normal',
            ),
        )
    )

    return fig
