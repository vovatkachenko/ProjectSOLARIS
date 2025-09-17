from app import app
import layout
import callbacks

from graph_utils import generate_graph_from_params

# Ініціалізація глобальних даних, які будуть потрібні для layout
from callbacks import G, positions

initial_node_factions = {str(node): G.nodes[node]['faction'] for node in G.nodes()}

# Додаємо кастомні стилі для body та html, щоб прибрати margin та padding
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            html, body {
                margin: 0;
                padding: 0;
                margin-right: 7px;
                height: 100%;
                width: 100%;
                background-color: black;
                color: white;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

app.layout = layout.get_layout(initial_node_factions, positions)

if __name__ == '__main__':
    app.run(debug=True, host='localhost', port=8050) #set 0.0.0.0 before deployment
