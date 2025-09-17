import dash
import flask

app = dash.Dash(__name__, suppress_callback_exceptions=True)
server = app.server

@server.route('/data/<path:path>')
def serve_data(path):
    return flask.send_from_directory('data', path)
