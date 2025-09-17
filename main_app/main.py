import dash
from dash import html, dcc, Input, Output, State, callback_context
import networkx as nx
import json
import base64
from datetime import datetime
from graph_generator import generate_star_sector
from visualization import create_star_sector_figure

DEFAULT_PARAMS = {
    'num_clusters': 4,
    'nodes_per_cluster': 55,
    'cluster_radius': 95,
    'cluster_distance': 210,
    'max_degree': 3,
    'intercluster_links': 1,
    'min_dist': 5
}

app = dash.Dash(__name__, suppress_callback_exceptions=True)
server = app.server

faction_colors = {
    'Imperium': '#a80e00',
    'Free CORPS': '#01df60',
    'Northen Union': '#84d6be',
    'Wild Space': "#000000"
}

def generate_graph_from_params(params):
    G, positions, factions = generate_star_sector(
        params['num_clusters'],
        params['nodes_per_cluster'],
        params['cluster_radius'],
        params['cluster_distance'],
        max_degree=params['max_degree'],
        intercluster_links=params['intercluster_links'],
        min_dist=params['min_dist']
    )
    return G, positions, factions

# Глобальні змінні для графа
G, positions, factions = generate_graph_from_params(DEFAULT_PARAMS)
initial_node_factions = {str(node): G.nodes[node]['faction'] for node in G.nodes()}

def create_figure_from_graph(G_local, positions_local):
    node_colors_local = [faction_colors[G_local.nodes[node]['faction']] for node in G_local.nodes()]
    unique_factions_local = list(set([G_local.nodes[n]['faction'] for n in G_local.nodes()]))
    fig_local = create_star_sector_figure(G_local, positions_local, unique_factions_local, faction_colors, node_colors=node_colors_local)
    fig_local.update_layout(dragmode='pan', plot_bgcolor='black', paper_bgcolor='black')
    return fig_local

def create_system_page(node_id):
    node = G.nodes[node_id]
    resource_list = [html.Li(res) for res in node.get('resources', [])]

    return html.Div([
        html.H2(node.get('name', 'Unknown System'), style={'marginBottom': '20px'}),
        html.Div([
            html.Div([
                html.P([html.Strong("Faction: "), node.get('faction', 'N/A')]),
                html.P(f"Population: {node.get('population', 'N/A'):,}" if node.get('population') is not None else "Population: N/A"),
                html.P(f"Tech level: {node.get('tech_level', 'N/A')}"),
                html.P(f"Infrastructure: {node.get('infrastructure', 'N/A')}"),
                html.P(f"Station: {'Yes' if node.get('has_station', False) else 'No'}"),
                html.P(f"Planet: {'Yes' if node.get('has_planet', False) else 'No'}"),
                html.P(f"Moons: {node.get('moons', 0)}"),
            ], style={'flex': '1', 'paddingRight': '40px'}),
            html.Div([
                html.H4("Resources:"),
                html.Ul(resource_list)
            ], style={'flex': '1'})
        ], style={'display': 'flex', 'flexWrap': 'wrap'}),
        html.Br(),
        dcc.Link("← Back to map", href="/", style={'color': '#a80e00', 'fontWeight': 'bold', 'textDecoration': 'none'})
    ], style={'maxWidth': '700px', 'margin': 'auto', 'padding': '20px', 'backgroundColor': '#111',
              'borderRadius': '8px', 'boxShadow': '0 0 10px #a80e00'})

app.layout = html.Div([
    dcc.Location(id='url', refresh=False),

    # Постійний граф - завжди в DOM
    html.Div(
        dcc.Graph(
            id='star-sector-graph',
            config={'displayModeBar': True},
            style={'backgroundColor': 'black', 'height': '100vh', 'width': '100%'}
        ),
        id='graph-container',
        style={'height': '100vh', 'width': '100%', 'margin': '0', 'padding': '0', 'display': 'block'}
    ),

    # Контейнер сторінки системи, схований за замовчуванням
    html.Div(id='system-page-container', style={'display': 'none'}),

    # Сховища даних
    dcc.Store(id='graph-data', data={
        'node_factions': initial_node_factions,
        'positions': {str(k): v for k, v in positions.items()},
    }),
    dcc.Store(id='sidebar-collapsed', data=True),
    dcc.Store(id='last-clicked-node', data=None),
    
    # Сайдбар (залишаємо без змін)
    html.Div(id='sidebar', children=[
        html.Button("➡️", id="collapse-button", n_clicks=0, style={
            'backgroundColor': '#222',
            'color': 'white',
            'border': 'none',
            'fontSize': '16px',
            'cursor': 'pointer',
            'position': 'absolute',
            'top': '5px',
            'left': '-5px',
            'width': '30px',
            'height': '30px',
            'borderRadius': '4px',
            'zIndex': '1100'
        }),
        html.Div([
            html.H3("Налаштування генерації", style={'marginBottom': '10px'}),
            html.Label("Кількість кластерів"),
            dcc.Input(id='param-num-clusters', type='number', value=DEFAULT_PARAMS['num_clusters']),
            html.Label("Нодів на кластер"),
            dcc.Input(id='param-nodes-per-cluster', type='number', value=DEFAULT_PARAMS['nodes_per_cluster']),
            html.Label("Радіус кластера"),
            dcc.Input(id='param-cluster-radius', type='number', value=DEFAULT_PARAMS['cluster_radius']),
            html.Label("Відстань між кластерами"),
            dcc.Input(id='param-cluster-distance', type='number', value=DEFAULT_PARAMS['cluster_distance']),
            html.Label("Макс. степінь ноди"),
            dcc.Input(id='param-max-degree', type='number', value=DEFAULT_PARAMS['max_degree']),
            html.Label("Міжкластерні зв'язки"),
            dcc.Input(id='param-intercluster-links', type='number', value=DEFAULT_PARAMS['intercluster_links']),
            html.Label("Мін. відстань між нодами"),
            dcc.Input(id='param-min-dist', type='number', value=DEFAULT_PARAMS['min_dist']),
            html.Br(), html.Br(),
            html.Button("🔁 Згенерувати", id='generate-button', n_clicks=0),
            html.Hr(),
            html.Button("💾 Зберегти граф у JSON", id='save-graph-btn', n_clicks=0),
            dcc.Download(id="download-link"),
            html.Hr(),
            dcc.Upload(
                id='upload-graph-json',
                children=html.Button('📂 Імпортувати граф із JSON'),
                accept='.json',
                multiple=False
            ),
            html.Div(id='import-status', style={'marginTop': '10px', 'color': 'lightgreen'}),
        ])
    ], style={
        'position': 'fixed',
        'top': '20px',
        'right': '20px',
        'width': '320px',
        'backgroundColor': '#111',
        'color': 'white',
        'padding': '20px',
        'borderRadius': '10px',
        'boxShadow': '0 0 10px #a80e00',
        'zIndex': 1000,
        'overflowY': 'auto',
        'maxHeight': '95vh',
        'transition': 'transform 0.3s ease-in-out',
        'transform': 'translateX(360px)',  # сайдбар згорнутий за замовчуванням
    })
], style={'backgroundColor': 'black', 'color': 'white', 'minHeight': '100vh', 'padding': '20px'})

@app.callback(
    # Управляємо видимістю графа і сторінки системи + оновлюємо контент системи
    Output('graph-container', 'style'),
    Output('system-page-container', 'children'),
    Output('system-page-container', 'style'),
    Input('url', 'pathname')
)
def display_page(pathname):
    if pathname == '/' or pathname == '':
        # Показати граф, сховати сторінку системи
        return {'display': 'block', 'height': '100vh', 'width': '100%', 'margin': '0', 'padding': '0'}, None, {'display': 'none'}
    elif pathname.startswith('/system/'):
        node_id_str = pathname.split('/system/')[1]
        try:
            node_id = int(node_id_str)
            if node_id in G.nodes():
                system_layout = create_system_page(node_id)
                # Сховати граф, показати сторінку системи
                return {'display': 'none'}, system_layout, {'display': 'block'}
        except ValueError:
            pass
    # За замовчуванням показуємо граф і повідомлення
    not_found_layout = html.Div([
        html.H3("Page not found"),
        dcc.Link("← Back to map", href="/", style={'color': '#a80e00', 'fontWeight': 'bold', 'textDecoration': 'none'})
    ], style={'color': 'white', 'padding': '20px', 'backgroundColor': 'black'})
    return {'display': 'block'}, not_found_layout, {'display': 'block'}

@app.callback(
    Output('url', 'pathname'),
    Output('last-clicked-node', 'data'),
    Input('star-sector-graph', 'clickData'),
    State('last-clicked-node', 'data'),
    prevent_initial_call=True
)
def on_node_click(clickData, last_clicked_node):
    if clickData and 'points' in clickData:
        point = clickData['points'][0]
        node_index = point['pointIndex']
        node_id = list(G.nodes())[node_index]

        # Завжди оновлюємо url навіть якщо клікнули той самий node
        pathname = f"/system/{node_id}"

        if last_clicked_node == node_id:
            return pathname + "?refresh=" + datetime.now().isoformat(), node_id  # Унікальне посилання
        return pathname, node_id

    return dash.no_update, last_clicked_node

@app.callback(
    Output('graph-data', 'data'),
    Output('import-status', 'children'),
    Output('upload-graph-json', 'contents'),
    Input('generate-button', 'n_clicks'),
    Input('upload-graph-json', 'contents'),
    Input('sidebar-collapsed', 'data'),
    State('param-num-clusters', 'value'),
    State('param-nodes-per-cluster', 'value'),
    State('param-cluster-radius', 'value'),
    State('param-cluster-distance', 'value'),
    State('param-max-degree', 'value'),
    State('param-intercluster-links', 'value'),
    State('param-min-dist', 'value'),
    prevent_initial_call=True
)
def update_graph_and_import_status(n_clicks_generate, uploaded_contents, sidebar_collapsed,
                                   num_clusters, nodes_per_cluster, cluster_radius,
                                   cluster_distance, max_degree, intercluster_links, min_dist):

    triggered = callback_context.triggered_id
    global G, positions, factions

    if triggered == 'generate-button':
        G, positions, factions = generate_graph_from_params({
            'num_clusters': num_clusters,
            'nodes_per_cluster': nodes_per_cluster,
            'cluster_radius': cluster_radius,
            'cluster_distance': cluster_distance,
            'max_degree': max_degree,
            'intercluster_links': intercluster_links,
            'min_dist': min_dist
        })

        node_factions = {str(n): G.nodes[n]['faction'] for n in G.nodes()}
        # При генерації очищуємо повідомлення
        return {
            'node_factions': node_factions,
            'positions': {str(k): v for k, v in positions.items()}
        }, '', None

    elif triggered == 'upload-graph-json' and uploaded_contents:
        try:
            content_type, content_string = uploaded_contents.split(',')
            decoded = base64.b64decode(content_string)
            json_data = json.loads(decoded.decode('utf-8'))

            G = nx.node_link_graph(json_data)
            positions = nx.get_node_attributes(G, 'pos')

            node_factions = {str(n): G.nodes[n]['faction'] for n in G.nodes()}

            return {
                'node_factions': node_factions,
                'positions': {str(k): v for k, v in positions.items()}
            }, "Граф успішно імпортовано ✅", None

        except Exception as e:
            return dash.no_update, f"❌ Помилка імпорту: {str(e)}", None

    elif triggered == 'sidebar-collapsed':
        # Очищаємо import-status при згортанні сайдбару
        return dash.no_update, '', dash.no_update

    return dash.no_update, dash.no_update, dash.no_update

@app.callback(
    Output('star-sector-graph', 'figure'),
    Input('graph-data', 'data'),
    State('star-sector-graph', 'figure'),
    prevent_initial_call=False
)
def update_graph_figure(graph_data, current_fig):
    global G, positions

    # Якщо graph_data відсутній або порожній — використовуємо глобальні значення
    if not graph_data or 'node_factions' not in graph_data or 'positions' not in graph_data:
        fig = create_figure_from_graph(G, positions)
        return fig

    node_factions = graph_data.get('node_factions', {})
    positions_data = graph_data.get('positions', {})

    # Оновлюємо фракції у графі
    for node_str, faction in node_factions.items():
        node_id = int(node_str)
        if node_id in G.nodes():
            G.nodes[node_id]['faction'] = faction

    # Конвертуємо позиції з str до int
    positions = {int(k): tuple(v) for k, v in positions_data.items()}

    fig = create_figure_from_graph(G, positions)
    return fig if fig else (current_fig or dash.no_update)

@app.callback(
    Output("download-link", "data"),
    Input("save-graph-btn", "n_clicks"),
    prevent_initial_call=True
)
def save_graph_to_json(n_clicks):
    if n_clicks:
        graph_json = nx.node_link_data(G)
        json_str = json.dumps(graph_json, indent=2)
        return dict(content=json_str, filename="star_sector_graph.json")
    return dash.no_update

@app.callback(
    Output('sidebar', 'style'),
    Output('collapse-button', 'children'),
    Output('sidebar-collapsed', 'data'),
    Input('collapse-button', 'n_clicks'),
    State('sidebar-collapsed', 'data'),
    State('sidebar', 'style'),
    prevent_initial_call=True
)
def toggle_sidebar(n_clicks, collapsed, current_style):
    collapsed = not collapsed
    new_style = current_style.copy() if current_style else {}

    if collapsed:
        new_style['transform'] = 'translateX(360px)'
        button_text = "➡️"
    else:
        new_style['transform'] = 'translateX(0px)'
        button_text = "⬅️"

    return new_style, button_text, collapsed

if __name__ == '__main__':
    app.run(debug=True)