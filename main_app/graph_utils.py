from dash import html, dcc
from graph_generator import generate_star_sector
from visualization import create_star_sector_figure
import random

# Початкові параметри
DEFAULT_PARAMS = {
    'num_clusters': 4,
    'nodes_per_cluster': 50,
    'cluster_radius': 90,
    'cluster_distance': 300,
    'max_degree': 3,
    'intercluster_links': 1,
    'min_dist': 5
}

# Стандартні кольори для базових фракцій
faction_colors = {
    'Imperium': '#a80e00',
    'Free CORPS': '#01df60',
    'Northern Union': '#84d6be',
    'Independent': "#000000"
}

def generate_graph_from_params(params):
    """
    Генерує граф на основі параметрів.
    Підтримує передачу фракцій двома способами у params:
    - 'faction_names': list of names
    - 'faction_max_clusters': dict mapping name -> max_clusters
    Або безпосередньо 'factions' як список dict {'name':..., 'max_clusters':...}.
    """
    # Якщо вже є готовий список фракцій у params, використовуємо його
    if 'factions' in params and params['factions']:
        factions = params['factions']
    else:
        # Отримаємо імена фракцій та їх обмеження на кластери (якщо передано)
        faction_names = params.get('faction_names', ["Independent"]) or ["Independent"]
        faction_max_clusters = params.get('faction_max_clusters', {}) or {}
        factions = []
        for name in faction_names:
            max_c = faction_max_clusters.get(name, 1)
            try:
                max_c = int(max_c)
            except Exception:
                max_c = 1
            factions.append({'name': name, 'max_clusters': max(1, max_c)})

    G, positions, factions_out = generate_star_sector(
        params['num_clusters'],
        params['nodes_per_cluster'],
        params['cluster_radius'],
        params['cluster_distance'],
        max_degree=params.get('max_degree', 3),
        intercluster_links=params.get('intercluster_links', 1),
        min_dist=params.get('min_dist', 5),
        factions=factions
    )
    return G, positions, factions_out


def create_figure_from_graph(G_local, positions_local, factions_list=None, custom_colors=None):
    """
    factions_list: список фракцій у графі
    custom_colors: словник кольорів фракцій, задаваних користувачем
    """
    if custom_colors is None:
        custom_colors = {}

    # Комбінуємо стандартні та кастомні кольори
    colors = faction_colors.copy()
    for k, v in (custom_colors.items() if custom_colors else []):
        colors[k] = v

    # Передаємо factions_list, щоб уникнути помилки
    if factions_list is None:
        factions_list = []

    fig = create_star_sector_figure(G_local, positions_local, factions_list, faction_colors=colors)
    fig.update_layout(dragmode='pan')
    return fig


def create_faction_list_input(factions):
    items = []
    for i, f in enumerate(factions):
        items.append(html.Div([
            dcc.Input(id={'type': 'faction-name', 'index': i}, type='text', value=f.get('name', ''), style={'width': '40%'}),
            dcc.Input(id={'type': 'faction-color', 'index': i}, type='text', value=f.get('color', '#888888'), style={'width': '20%'}),
            dcc.Input(id={'type': 'faction-max-clusters', 'index': i}, type='number', min=1, step=1,
                      value=f.get('max_clusters', 1), style={'width': '20%'}),
        ], style={'display': 'flex', 'gap': '8px', 'marginBottom': '6px'}))
    return items

import os
from dash import html

import os
from dash import html

def create_system_page(G, node_id):
    node = G.nodes[node_id]
    resource_list = [html.Li(res, style={'marginBottom': '4px'}) for res in node.get('resources', [])]

    megastructure = node.get('megastructure', None)

    megastructure_images = {
        "Dyson Sphere": "/data/dyson_sphere.jpg",
        "RingWorld": "/data/ringworld.jpg",
        "Space Fortress": "/data/space_fortress.jpg"
    }

    megastructure_img_src = megastructure_images.get(megastructure, None)

    return html.Div([
        html.H2(node.get('name', 'Unknown System'), style={
            'marginBottom': '20px',
            'color': '#00d4ff',
            'borderBottom': '2px solid #00d4ff',
            'paddingBottom': '10px'
        }),

        html.Div([
            html.Div([
                html.P([html.Strong("Faction: "), node.get('faction', 'N/A')]),
                html.P(f"Population: {node.get('population', 'N/A'):,}" if node.get('population') is not None else "Population: N/A"),
                html.P(f"Capitalization: {node.get('capitalization', 'N/A'):,}" if node.get('capitalization') is not None else "Capitalization: N/A"),
                html.P(f"Tech level: {node.get('tech_level', 'N/A')}"),
                html.P(f"Infrastructure: {node.get('infrastructure', 'N/A')}"),
                html.P(f"Star type: {node.get('star_type', 'N/A')}"),
                html.P(f"Station: {'Yes' if node.get('has_station', False) else 'No'}"),
                html.P(f"Planet: {'Yes' if node.get('has_planet', False) else 'No'}"),
                html.P(f"Planet type: {node.get('planet_type', 'N/A')}"),
                html.P(f"Planet size (Earth diameters): {node.get('planet_size', 'N/A')}"),
                html.P(f"Moons: {node.get('moons', 0)}"),
            ], style={
                'flex': '1',
                'padding': '20px',
                'marginRight': '20px',
                'backgroundColor': '#333',
                'borderRadius': '10px',
                'boxShadow': '0 0 10px rgba(0, 212, 255, 0.3)'
            }),

            html.Div([
                html.H4("Resources:", style={'color': "#fff700", 'marginBottom': '10px'}),
                html.Ul(resource_list, style={
                    'listStyleType': 'square',
                    'paddingLeft': '20px',
                    'fontSize': '20px',
                })
            ], style={
                'flex': '1',
                'padding': '20px',
                'backgroundColor': '#333',
                'borderRadius': '10px',
                'boxShadow': '0 0 10px rgba(0, 212, 255, 0.3)'
            }),
        ], style={'display': 'flex', 'flexWrap': 'wrap', 'gap': '20px'}),

        # Мегаструктура: назва + зображення
        html.Div([
            html.H3("Megastructure: " + (megastructure if megastructure else "None"), style={
                'color': '#00ff99',
                'marginBottom': '10px',
                'textAlign': 'center',
                'textShadow': '0 0 5px #00ff99'
            }),
            megastructure_img_src and html.Img(
                src=megastructure_img_src,
                style={
                    'display': 'block',
                    'margin': '0 auto',
                    'maxWidth': '300px',
                    'height': 'auto',
                    'borderRadius': '10px',
                    'boxShadow': '0 0 15px rgba(0, 255, 153, 0.6)'
                }
            )
        ], style={
            'marginTop': '30px',
            'padding': '20px',
            'backgroundColor': '#222',
            'borderRadius': '10px',
            'boxShadow': '0 0 15px rgba(0, 255, 153, 0.6)'
        }),

        html.Div([
            html.Button("⟵ Back to Map", id={'type': 'dynamic-button', 'id': 'back-to-map-button'}, style={
                'marginTop': '30px',
                'padding': '12px 24px',
                'fontSize': '16px',
                'fontWeight': 'bold',
                'backgroundColor': '#00d4ff',
                'color': '#000',
                'border': 'none',
                'borderRadius': '8px',
                'cursor': 'pointer',
                'boxShadow': '0 0 10px rgba(0, 212, 255, 0.5)',
                'transition': 'background-color 0.3s ease',
            })
        ])
    ], style={
        'padding': '30px',
        'backgroundColor': '#1a1a1a',
        'color': 'white',
        'borderRadius': '15px',
        'maxWidth': '900px',
        'margin': 'auto',
        'marginTop': '40px',
        'boxShadow': '0 0 30px rgba(0, 212, 255, 0.2)'
    })



