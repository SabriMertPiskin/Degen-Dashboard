# sidebar.py

from dash import html, dcc
import dash_bootstrap_components as dbc # <-- EKSİK OLAN SATIR BUYDU


# Menü için temel CSS stilleri
SIDEBAR_STYLE = {
    "position": "fixed",
    "top": 0,
    "left": 0,
    "bottom": 0,
    "width": "20rem",
    "padding": "2rem 1rem",
    "background-color": "#f8f9fa",
}

layout = html.Div(
    [
        html.H2("Quant Dashboard", className="display-4"),
        html.Hr(),
        html.P(
            "Piyasa Analiz Araçları", className="lead"
        ),
        html.Hr(),
        dbc.Nav(  # Bootstrap Nav bileşeni kullanılıyor
            [
                dbc.NavLink("Ana Sayfa", href="/", active="exact"),
                dbc.NavLink("Piyasa Nabzı", href="/market-pulse", active="exact"),
                dbc.NavLink("Faiz Eğrisi Analizi", href="/yield-curve", active="exact"),
            ],
            vertical=True,
            pills=True,
        ),
    ],
    style=SIDEBAR_STYLE,
)