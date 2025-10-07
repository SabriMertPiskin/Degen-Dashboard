# app.py

from dash import Dash, html, dcc
from dash.dependencies import Input, Output
import dash_bootstrap_components as dbc

# Kendi modüllerimizi import edelim
from sidebar import layout as sidebar_layout
from pages import home_page, market_pulse_page, yield_curve_page

# Dash uygulamasını, Bootstrap temasıyla birlikte başlat
app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP], suppress_callback_exceptions=True)
app.title = "Quant Dashboard"

# İçerik alanı için CSS stili
CONTENT_STYLE = {
    "margin-left": "22rem",
    "margin-right": "2rem",
    "padding": "2rem 1rem",
}

# Uygulamanın genel yerleşimi: Kenar menüsü + değişecek içerik alanı
app.layout = html.Div([
    dcc.Location(id="url", refresh=False),  # Tarayıcıdaki URL'yi takip eder
    sidebar_layout,                         # Sol taraftaki menü (sabit)
    html.Div(id="page-content", style=CONTENT_STYLE) # İçeriğin yükleneceği alan
])


# URL'ye göre doğru sayfayı göstermemizi sağlayan ana callback fonksiyonu
@app.callback(Output("page-content", "children"), [Input("url", "pathname")])
def display_page(pathname):
    if pathname == '/market-pulse':
        return market_pulse_page.layout
    elif pathname == '/yield-curve': 
        return yield_curve_page.layout
    elif pathname == '/':
        return home_page.layout
    else:
        # Eğer girilen URL bulunamazsa 404 sayfası göster
        return html.Div(
            dbc.Container(
                [
                    html.H1("404: Sayfa Bulunamadı", className="text-danger"),
                    html.Hr(),
                    html.P(f"'{pathname}' URL yoluna karşılık gelen bir sayfa bulunamadı..."),
                ],
                fluid=True,
                className="py-3",
            ),
            className="p-3 bg-light rounded-3",
        )

# Web sunucusunu çalıştır
if __name__ == '__main__':
    app.run(debug=True)