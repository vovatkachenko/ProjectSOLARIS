import dash
from dash import Input, Output, State, ALL, callback_context, html, dcc

from datetime import datetime
import json
import base64
import networkx as nx

from app import app
from graph_utils import generate_graph_from_params, create_figure_from_graph, create_system_page

# Глобальні змінні
G, positions, factions = generate_graph_from_params({
    'num_clusters': 4,
    'nodes_per_cluster': 55,
    'cluster_radius': 95,
    'cluster_distance': 210,
    'max_degree': 3,
    'intercluster_links': 1,
    'min_dist': 5,
    'faction_names': ["Independent"]
})

from dash.exceptions import PreventUpdate

@app.callback(
    Output('graph-container', 'style'),
    Output('system-page-container', 'children'),
    Output('system-page-container', 'style'),
    Output('selected-node-id', 'data'),
    Input('star-sector-graph', 'clickData'),
    Input({'type': 'dynamic-button', 'id': ALL}, 'n_clicks'),
    State('selected-node-id', 'data'),
    prevent_initial_call=True,
)
def toggle_view(click_data, back_clicks, selected_node_id):
    ctx = callback_context
    triggered_id = ctx.triggered_id

    # Повернення до карти
    if isinstance(triggered_id, dict) and triggered_id.get('id') == 'back-to-map-button':
        return {'display': 'block'}, None, {'display': 'none'}, None

    # Перехід до системи
    if click_data:
        point = click_data['points'][0]
        node_index = point['pointIndex']
        node_id = list(G.nodes())[node_index]

        if node_id in G.nodes():
            layout = create_system_page(G, node_id)
            return {'display': 'none'}, layout, {'display': 'block'}, node_id

    raise PreventUpdate


# --- Оновлення списку кастомних фракцій ---
@app.callback(
    Output('faction-list', 'children'),
    Input('custom-factions', 'data')
)
def render_faction_list(custom_factions):
    if not custom_factions:
        return []
    items = []
    for i, faction in enumerate(custom_factions):
        name = faction.get('name', '')
        color = faction.get('color', '#888888')
        max_clusters = faction.get('max_clusters', '')  # Нове поле

        items.append(html.Div([
            dcc.Input(
                id={'type': 'faction-name', 'index': i},
                type='text',
                value=name,
                style={'width': '40%', 'marginRight': '5px', 'color': 'black'},
                readOnly=True
            ),
            dcc.Input(
                id={'type': 'faction-color', 'index': i},
                type='text',
                value=color,
                placeholder="#RRGGBB",
                style={'width': '20%', 'marginRight': '5px', 'fontFamily': 'monospace'},
                readOnly=True
            ),
            dcc.Input(
                id={'type': 'faction-max-clusters', 'index': i},
                type='number',
                min=1,
                step=1,
                value=max_clusters if max_clusters != '' else 1,
                placeholder="Max clusters",
                style={'width': '20%', 'marginRight': '5px', 'color': 'black'},
                readOnly=True
            ),
            html.Button('❌', id={'type': 'remove-faction', 'index': i}, n_clicks_timestamp=-1,
                        style={'backgroundColor': '#900', 'color': 'white', 'border': 'none', 'cursor': 'pointer'})
        ], style={'display': 'flex', 'alignItems': 'center', 'marginBottom': '5px'}))
    return items


# --- Управління додаванням, видаленням та редагуванням кастомних фракцій ---
@app.callback(
    Output('custom-factions', 'data'),
    Output('new-faction-name', 'value'),
    Output('new-faction-color', 'value'),
    Output('new-faction-max-clusters', 'value'),
    Input('add-faction-button', 'n_clicks'),
    Input({'type': 'remove-faction', 'index': ALL}, 'n_clicks_timestamp'),
    Input({'type': 'faction-name', 'index': ALL}, 'value'),
    Input({'type': 'faction-color', 'index': ALL}, 'value'),
    Input({'type': 'faction-max-clusters', 'index': ALL}, 'value'),
    State('new-faction-name', 'value'),
    State('new-faction-color', 'value'),
    State('new-faction-max-clusters', 'value'),
    State('custom-factions', 'data'),
    prevent_initial_call=True
)
def manage_custom_factions(add_clicks, remove_timestamps,
                           names, colors, max_clusters_list,
                           new_name, new_color, new_max_clusters,
                           custom_factions):
    ctx = callback_context
    # Доступ до глобальних даних графа
    global G, factions
    if not ctx.triggered:
        raise PreventUpdate

    triggered = ctx.triggered[0]['prop_id'].split('.')[0]
    updated_factions = custom_factions.copy() if custom_factions else []

    # Додавання нової фракції
    if triggered == 'add-faction-button':
        if new_name and new_name.strip():
            if not any(f['name'].lower() == new_name.lower() for f in updated_factions):
                try:
                    max_clusters_val = int(new_max_clusters)
                    if max_clusters_val < 1:
                        max_clusters_val = 1
                except Exception:
                    max_clusters_val = 1
                new_faction = {
                    'name': new_name.strip(),
                    'color': new_color if new_color else '#888888',
                    'max_clusters': max_clusters_val
                }
                updated_factions.append(new_faction)
                return updated_factions, '', '#888888', 1
        return dash.no_update, dash.no_update, dash.no_update, dash.no_update

    # Видалення фракції
    if 'remove-faction' in triggered:
        filtered = [(i, ts) for i, ts in enumerate(remove_timestamps) if ts and ts != -1]
        if filtered:
            remove_idx, _ = max(filtered, key=lambda x: x[1])
            if len(updated_factions) > 1:
                # перед видаленням — замінимо вузли цієї фракції на "Independent" або іншу наявну
                try:
                    removed_name = updated_factions[remove_idx].get('name')
                    # вибираємо fallback ім'я (наприклад, перша фракція після видалення)
                    fallback = None
                    for i, ff in enumerate(updated_factions):
                        if i != remove_idx:
                            fallback = ff.get('name')
                            break
                    if fallback is None:
                        fallback = "Independent"
                    for node in list(G.nodes()):
                        if G.nodes[node].get('faction') == removed_name:
                            G.nodes[node]['faction'] = fallback
                    # також оновимо глобальний factions (видалимо запис з таким ім'ям)
                    try:
                        factions = [ff for ff in factions if not (isinstance(ff, dict) and ff.get('name') == removed_name)]
                    except Exception:
                        pass
                except Exception:
                    pass

                updated_factions.pop(remove_idx)
                return updated_factions, dash.no_update, dash.no_update, dash.no_update
        return dash.no_update, dash.no_update, dash.no_update, dash.no_update

    # Редагування назв, кольорів і max_clusters
    if (triggered.startswith('{"type":"faction-name"') or
        triggered.startswith('{"type":"faction-color"') or
        triggered.startswith('{"type":"faction-max-clusters"')):
        length = min(len(updated_factions), len(names), len(colors), len(max_clusters_list))
        for i in range(length):
            new_faction_name = names[i].strip() if names[i] and names[i].strip() else updated_factions[i]['name']

            new_faction_color = colors[i] if colors[i] else updated_factions[i].get('color', '#888888')
            # Простий валідатор hex кольору
            if isinstance(new_faction_color, str):
                c = new_faction_color.strip()
                if not (c.startswith('#') and (len(c) == 7 or len(c) == 4)):
                    new_faction_color = '#888888'

            try:
                new_max_clusters_val = int(max_clusters_list[i])
                if new_max_clusters_val < 1:
                    new_max_clusters_val = 1
            except Exception:
                new_max_clusters_val = updated_factions[i].get('max_clusters', 1)

            # Якщо було перейменування фракції — оновлюємо атрибут 'faction' у всіх вузлах графа
            try:
                old_name = None
                if custom_factions and i < len(custom_factions):
                    old_name = custom_factions[i].get('name')
                if old_name and old_name != new_faction_name:
                    for node in list(G.nodes()):
                        if G.nodes[node].get('faction') == old_name:
                            G.nodes[node]['faction'] = new_faction_name
                    # також оновимо глобальний список factions, якщо він містить такі записи
                    try:
                        for ff in factions:
                            if isinstance(ff, dict) and ff.get('name') == old_name:
                                ff['name'] = new_faction_name
                    except Exception:
                        pass
            except Exception:
                pass

            updated_factions[i] = {
                'name': new_faction_name,
                'color': new_faction_color,
                'max_clusters': new_max_clusters_val
            }
        return updated_factions, dash.no_update, dash.no_update, dash.no_update

    return dash.no_update, dash.no_update, dash.no_update, dash.no_update


# --- Генерація або імпорт графа ---
@app.callback(
    Output('graph-data', 'data'),
    Output('import-status', 'children'),
    Output('upload-graph-json', 'contents'),
    Input('generate-button', 'n_clicks'),
    Input('upload-graph-json', 'contents'),
    State('param-num-clusters', 'value'),
    State('param-nodes-per-cluster', 'value'),
    State('param-cluster-radius', 'value'),
    State('param-cluster-distance', 'value'),
    State('param-max-degree', 'value'),
    State('param-intercluster-links', 'value'),
    State('param-min-dist', 'value'),
    State('custom-factions', 'data'),
    prevent_initial_call=True
)
def update_graph_and_import_status(n_clicks_generate, uploaded_contents,
                                   num_clusters, nodes_per_cluster, cluster_radius,
                                   cluster_distance, max_degree, intercluster_links, min_dist,
                                   custom_factions):
    global G, positions, factions
    triggered = callback_context.triggered_id

    if triggered == 'generate-button':
        # Витягуємо назви та обмеження max_clusters
        faction_names = []
        faction_max_clusters = {}
        if custom_factions:
            for f in custom_factions:
                faction_names.append(f['name'])
                faction_max_clusters[f['name']] = f.get('max_clusters', 1)
        else:
            faction_names = ["Independent"]

        G, positions, factions = generate_graph_from_params({
            'num_clusters': num_clusters,
            'nodes_per_cluster': nodes_per_cluster,
            'cluster_radius': cluster_radius,
            'cluster_distance': cluster_distance,
            'max_degree': max_degree,
            'intercluster_links': intercluster_links,
            'min_dist': min_dist,
            'faction_names': faction_names,
            'faction_max_clusters': faction_max_clusters  # передамо обмеження
        })

        node_factions = {str(n): G.nodes[n]['faction'] for n in G.nodes()}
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

    return dash.no_update, dash.no_update, dash.no_update


# --- Оновлення графу ---
@app.callback(
    Output('star-sector-graph', 'figure'),
    Input('graph-data', 'data'),
    Input('custom-factions', 'data'),
    prevent_initial_call=False
)
def update_graph_figure(graph_data, custom_factions):
    global G, positions, factions

    # Якщо кастомні фракції передано — скористаємося ними для побудови областей
    def _factions_to_list(flist):
        if not flist:
            return None
        out = []
        for f in flist:
            if isinstance(f, dict):
                name = f.get('name')
                if name:
                    out.append(name)
            elif isinstance(f, str):
                out.append(f)
        return out if out else None

    if not graph_data or 'node_factions' not in graph_data or 'positions' not in graph_data:
        # Повернемо фігуру, використовуючи або custom_factions, або глобальні factions
        factions_list = _factions_to_list(custom_factions) if custom_factions else (_factions_to_list(factions) if factions else None)
        return create_figure_from_graph(G, positions, factions_list=factions_list)

    node_factions = graph_data.get('node_factions', {})
    positions_data = graph_data.get('positions', {})

    for node_str, faction in node_factions.items():
        node_id = int(node_str)
        if node_id in G.nodes():
            G.nodes[node_id]['faction'] = faction

    positions = {int(k): tuple(v) for k, v in positions_data.items()}

    # Підготовка словника кольорів для кастомних фракцій
    custom_colors = {}
    if custom_factions:
        for f in custom_factions:
            name = f.get('name')
            color = f.get('color')
            if name and color:
                custom_colors[name] = color

    factions_list = _factions_to_list(custom_factions) if custom_factions else (_factions_to_list(factions) if factions else None)

    return create_figure_from_graph(G, positions, factions_list=factions_list, custom_colors=custom_colors)



# --- Зберегти граф ---
@app.callback(
    Output("download-link", "data"),
    Input("save-graph-btn", "n_clicks"),
    prevent_initial_call=True
)
def save_graph_to_json(n_clicks):
    global G
    if n_clicks:
        graph_json = nx.node_link_data(G)
        return dict(content=json.dumps(graph_json, indent=2), filename="star_sector_graph.json")
    return dash.no_update


# --- Згорнути/розгорнути сайдбар ---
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
        button_text = "⚙️"
    else:
        new_style['transform'] = 'translateX(0px)'
        button_text = "⚙️"

    return new_style, button_text, collapsed
