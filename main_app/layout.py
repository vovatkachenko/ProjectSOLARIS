# layout.py
from dash import html, dcc
from graph_utils import DEFAULT_PARAMS

def get_sidebar_layout():
    sidebar_style = {
        'position': 'fixed',
        'top': '20px',
        'right': '25px',
        'width': '320px',
        'backgroundColor': '#121212',
        'color': 'white',
        'padding': '20px',
        'borderRadius': '15px',
        'boxShadow': '2px 0 12px rgba(0, 212, 255, 0.3)',
        'zIndex': 1000,
        'overflowY': 'auto',
        'maxHeight': '95vh',
        'fontFamily': "'Orbitron', sans-serif",
        'transition': 'transform 0.3s ease-in-out',
        'transform': 'translateX(360px)',  # initially hidden
        'display': 'flex',
        'flexDirection': 'column',
        'gap': '15px',

        # Subtle scrollbar (Chrome/Edge/Safari support)
        'scrollbarWidth': 'thin',             # Firefox
        'scrollbarColor': '#121212 #121212', # Firefox
    }

    button_style = {
        'backgroundColor': '#121212',
        'color': 'white',
        'border': 'none',
        'fontSize': '20px',
        'cursor': 'pointer',
        'position': 'absolute',
        'top': '5px',
        'left': '-5px',  # shifted left so button is visible
        'width': '35px',
        'height': '35px',
        'borderRadius': '6px',
        'boxShadow': '0 0 0px #00d4ff',
        'zIndex': '1100'
    }

    input_style = {
        'backgroundColor': '#222',
        'color': 'white',
        'border': '1px solid #00d4ff',
        'borderRadius': '6px',
        'padding': '8px',
        'marginBottom': '15px',  # Збільшено для кращого відступу
        'width': '100%',         # Поля на всю ширину
        'fontFamily': "'Orbitron', sans-serif",
        'fontSize': '14px',
        'boxSizing': 'border-box',
    }

    button_generate_style = {
        'backgroundColor': '#00d4ff',
        'color': '#000',
        'border': 'none',
        'borderRadius': '10px',
        'padding': '10px',
        'cursor': 'pointer',
        'fontWeight': 'bold',
        'fontFamily': "'Orbitron', sans-serif",
        'fontSize': '16px',
        'marginTop': '10px',
        'marginLeft': '5px',
        'boxShadow': '0 0 10px #00d4ff',
        'transition': 'background-color 0.3s ease',
    }

    return html.Div(id='sidebar', children=[
        html.Button("⚙️", id="collapse-button", n_clicks=0, style=button_style),

        html.Div([
            html.H3("Generation Settings", style={'marginBottom': '10px', 'color': '#00d4ff', 'fontWeight': 'bold'}),

            html.Label("Number of Clusters"),
            dcc.Input(id='param-num-clusters', type='number', value=DEFAULT_PARAMS['num_clusters'], style=input_style),

            html.Label("Nodes per Cluster"),
            dcc.Input(id='param-nodes-per-cluster', type='number', value=DEFAULT_PARAMS['nodes_per_cluster'], style=input_style),

            html.Label("Cluster Radius"),
            dcc.Input(id='param-cluster-radius', type='number', value=DEFAULT_PARAMS['cluster_radius'], style=input_style),

            html.Label("Distance Between Clusters"),
            dcc.Input(id='param-cluster-distance', type='number', value=DEFAULT_PARAMS['cluster_distance'], style=input_style),

            html.Label("Max Node Degree"),
            dcc.Input(id='param-max-degree', type='number', value=DEFAULT_PARAMS['max_degree'], style=input_style),

            html.Label("Intercluster Links"),
            dcc.Input(id='param-intercluster-links', type='number', value=DEFAULT_PARAMS['intercluster_links'], style=input_style),

            html.Label("Min Distance Between Nodes"),
            dcc.Input(id='param-min-dist', type='number', value=DEFAULT_PARAMS['min_dist'], style=input_style),

            html.Br(),
            html.Button("🔁 Generate", id='generate-button', n_clicks=0, style=button_generate_style),

            html.Hr(style={'borderColor': '#00d4ff', 'marginTop': '20px', 'marginBottom': '10px'}),

            html.H4("Factions", style={'color': '#00d4ff'}),
            
            html.Label("Faction Name"),
            dcc.Input(id='new-faction-name', type='text', placeholder='Faction Name', style=input_style),

            html.Label("Faction Color (HEX)"),
            dcc.Input(id='new-faction-color', type='text', value='#a80e00', placeholder='#HEX-code', style=input_style),

            html.Label("Max Clusters per Faction"),
            dcc.Input(id='new-faction-max-clusters', type='number', min=1, step=1, value=1, placeholder='Count', style=input_style),

            html.Button("➕ Add Faction", id='add-faction-button', n_clicks=0, style={
                'marginTop': '5px',
                'cursor': 'pointer',
                'borderRadius': '6px',
                'backgroundColor': '#00d4ff',
                'color': '#000',
                'padding': '8px 12px',
                'fontWeight': 'bold',
                'boxShadow': '0 0 8px #00d4ff',
                'marginLeft': '5px',
            }),

            html.Div(id='faction-list', style={'marginTop': '10px'}),

            html.Hr(style={'borderColor': '#00d4ff', 'marginTop': '20px', 'marginBottom': '10px'}),

            html.Button("💾 Save Graph to JSON", id='save-graph-btn', n_clicks=0, style={
                'backgroundColor': '#00d4ff',
                'color': '#000',
                'border': 'none',
                'borderRadius': '10px',
                'padding': '10px',
                'cursor': 'pointer',
                'fontWeight': 'bold',
                'fontFamily': "'Orbitron', sans-serif",
                'fontSize': '16px',
                'boxShadow': '0 0 10px #00d4ff',
                'transition': 'background-color 0.3s ease',
                'marginLeft': '5px',
            }),

            dcc.Download(id="download-link"),

            html.Hr(style={'borderColor': '#00d4ff', 'marginTop': '20px', 'marginBottom': '10px'}),

            dcc.Upload(
                id='upload-graph-json',
                children=html.Button('📂 Import Graph from JSON', style={
                    'backgroundColor': '#00d4ff',
                    'color': '#000',
                    'border': 'none',
                    'borderRadius': '10px',
                    'padding': '10px',
                    'cursor': 'pointer',
                    'fontWeight': 'bold',
                    'fontFamily': "'Orbitron', sans-serif",
                    'fontSize': '16px',
                    'boxShadow': '0 0 10px #00d4ff',
                    'transition': 'background-color 0.3s ease',
                    'width': '100%',
                    'marginLeft': '5px',
                }),
                accept='.json',
                multiple=False
            ),

            html.Div(id='import-status', style={'marginTop': '10px', 'color': 'lightgreen'}),
        ], style={'position': 'relative', 'paddingTop': '40px', 'flex': '1', 'overflowY': 'auto', 'paddingLeft': '5px'})
    ], style=sidebar_style)


def get_layout(initial_node_factions, positions):
    return html.Div([
        dcc.Location(id='url', refresh=False),

        html.Div(
            dcc.Graph(
                id='star-sector-graph',
                config={'displayModeBar': True},
                style={'backgroundColor': 'black', 'height': '100vh', 'width': '100%'}
            ),
            id='graph-container',
            style={'height': '100vh', 'width': '100%', 'margin': '0', 'padding': '0', 'display': 'block'}
        ),

        html.Div(id='system-page-container', style={'display': 'none'}),

        dcc.Store(id='graph-data', data={
            'node_factions': initial_node_factions,
            'positions': {str(k): v for k, v in positions.items()},
        }),
        dcc.Store(id='sidebar-collapsed', data=True),
        dcc.Store(id='last-clicked-node', data=None),
        dcc.Store(id='selected-node-id'),

        dcc.Store(
            id='custom-factions',
            data=[
                {'name': 'Independent', 'color': '#000000', 'max_clusters': 1}
            ]
        ),

        get_sidebar_layout()
    ], style={'backgroundColor': 'black', 'color': 'white', 'minHeight': '100vh', 'padding': '20px'})
