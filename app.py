
import dash
from dash import dcc, html
from dash.dependencies import Input, Output




from dash import dash_table
from dash.dependencies import Input, Output
import plotly.express as px
import pandas as pd
import numpy as np
import dash_table  # NEU: Für die Tabellen

# ------------------------------------
# 1. DATEN-INITIALISIERUNG
# ------------------------------------
t_labels = ["t1", "t2", "t3", "t4"]
t = np.arange(len(t_labels))

# Simulierte Zeitreihendaten
spannung = [5, 3, 4, 5]
stromverbrauch1 = [4, 2, 3, 4]
leistung = [5, 3, 4, 5]
MOTOR_LABELS = [f"Motor {i + 1}" for i in range(10)]

motor_data_values = {
    "Motor 1": [10, 8, 9, 11], "Motor 2": [8, 6, 7, 9], "Motor 3": [12, 10, 11, 15],
    "Motor 4": [5, 4, 5, 6], "Motor 5": [7, 5, 6, 8], "Motor 6": [9, 7, 8, 10],
    "Motor 7": [6, 5, 6, 7], "Motor 8": [11, 9, 10, 12], "Motor 9": [4, 3, 4, 5],
    "Motor 10": [13, 11, 12, 14],
}

df_motors = pd.DataFrame(motor_data_values)
df_motors['Zeit'] = t_labels
df_motors_melt = df_motors.melt(id_vars=['Zeit'], var_name='Motor', value_name='Strom [A]')

# Simulierte KPI-Daten (für die Tabellen)
kpi_data = {
    'Kennzahl': ['Signalstärke', 'Spannung Batterie', 'Verbrauchte Leistung', 'Kapazität'],
    'Wert': ['78%', '12.4 V', '5.2 kWh', '85%']
}
df_kpi = pd.DataFrame(kpi_data)

app = dash.Dash(__name__)


# ------------------------------------
# FUNKTION ZUM ERSTELLEN EINER KPI-TABELLE
# ------------------------------------
def create_kpi_table(title, value):
    """Erstellt eine einfache Dash DataTable für eine einzelne Kennzahl."""
    data = [{'Kennzahl': title, 'Wert': value}]
    df = pd.DataFrame(data)

    return html.Div(
        [
            dash_table.DataTable(
                id=f'table-{title.replace(" ", "-")}',
                columns=[{"name": i, "id": i} for i in df.columns],
                data=df.to_dict('records'),
                style_header={
                    'backgroundColor': 'rgb(230, 230, 230)',
                    'fontWeight': 'bold',
                    'border': '1px solid black'
                },
                style_cell={
                    'textAlign': 'center',
                    'minWidth': '100px', 'width': 'auto', 'maxWidth': '150px',
                    'whiteSpace': 'normal',
                    'border': '1px solid black'
                },
                # Optional: Verstecke die Kopfzeile, wenn du nur den Wert anzeigen willst
                # style_header={'display': 'none'}
            )
        ],
        style={'width': '24%', 'min-width': '150px', 'padding': '5px'}  # 24% für 4 Tabellen nebeneinander
    )


# ------------------------------------
# 2. DASH LAYOUT
# ------------------------------------

app.layout = html.Div(style={'padding': '20px'}, children=[
    html.H1("System-Überwachung (Dash-Dashboard)"),

    # Checkbox-Legende (über den Graphen)
    html.Div([
        html.Label('Motoren auswählen:', style={'fontWeight': 'bold', 'marginRight': '15px'}),
        dcc.Checklist(
            id='motor-checklist',
            options=[{'label': m, 'value': m} for m in MOTOR_LABELS],
            value=MOTOR_LABELS,
            inline=True,
            style={'display': 'flex', 'gap': '10px', 'flex-wrap': 'wrap'}
        ),
    ], style={'padding': '10px', 'background': '#f9f9f9', 'border': '1px solid #ddd', 'margin-bottom': '20px'}),

    html.Hr(),

    # Container für die 2x2 Anordnung der Graphen
    html.Div(style={'display': 'flex', 'flex-wrap': 'wrap', 'justify-content': 'space-between'}, children=[

        dcc.Graph(id='spannung-graph',
                  figure=px.line(x=t_labels, y=spannung, title='Spannung U [V]').update_layout(xaxis_title="Zeit",
                                                                                               yaxis_title="U [V]"),
                  style={'width': '49%', 'min-width': '350px', 'marginBottom': '20px'}),
        dcc.Graph(id='verbrauch-graph',
                  figure=px.line(x=t_labels, y=stromverbrauch1, title='Stromverbrauch I [A]').update_layout(
                      xaxis_title="Zeit", yaxis_title="I [A]"),
                  style={'width': '49%', 'min-width': '350px', 'marginBottom': '20px'}),
        dcc.Graph(id='leistung-graph',
                  figure=px.line(x=t_labels, y=leistung, title='Leistung P [W]').update_layout(xaxis_title="Zeit",
                                                                                               yaxis_title="P [W]"),
                  style={'width': '49%', 'min-width': '350px'}),
        dcc.Graph(id='motoren-graph', style={'width': '49%', 'min-width': '350px'})
    ]),

    html.Hr(),  # Trennlinie

    html.H2("Key Performance Indicators (KPIs)"),

    # NEU: Container für die 4 horizontalen Tabellen
    html.Div(style={'display': 'flex', 'flex-wrap': 'wrap', 'justify-content': 'space-between', 'padding-top': '20px'},
             children=[

                 # Erstelle die 4 Tabellen mit den simulierten KPI-Daten
                 create_kpi_table('Signalstärke', '78%'),
                 create_kpi_table('Spannung Batterie', '12.4 V'),
                 create_kpi_table('Verbrauchte Leistung', '5.2 kWh'),
                 create_kpi_table('Kapazität', '85%'),
             ]),
])


# ------------------------------------
# 3. DASH CALLBACK (Interaktivität)
# ------------------------------------

@app.callback(
    Output('motoren-graph', 'figure'),
    [Input('motor-checklist', 'value')]
)
def update_motoren_graph(selected_motors):
    if not selected_motors:
        return px.line(title="Keine Motoren ausgewählt").update_xaxes(showgrid=False, zeroline=False,
                                                                      showticklabels=False).update_yaxes(showgrid=False,
                                                                                                         zeroline=False,
                                                                                                         showticklabels=False)

    df_filtered = df_motors_melt[df_motors_melt['Motor'].isin(selected_motors)]

    fig = px.line(
        df_filtered,
        x='Zeit',
        y='Strom [A]',
        color='Motor',
        title='Strome an Motoren',
        markers=True
    )

    # Legenden-Platzierung unter der X-Achse
    fig.update_layout(
        xaxis_title="Zeit",
        yaxis_title="I [A]",
        legend_title="Motoren",
        transition_duration=500,
        margin=dict(b=150),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.5,
            xanchor="center",
            x=0.5
        )
    )

    return fig


# ------------------------------------
# 4. APP STARTEN
# ------------------------------------
server = app.server  # needed for gunicorn

if __name__ == '__main__':
    app.run(debug=False)