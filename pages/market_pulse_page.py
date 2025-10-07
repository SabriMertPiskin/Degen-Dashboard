# pages/market_pulse_page.py

from dash import html, dcc
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import dash_bootstrap_components as dbc
# Fonksiyon adını daha genele uygun olacak şekilde değiştirdik
from indicators.market_pulse import calculate_final_indicator

# 1. Nihai veriyi hesapla
print("Nihai Piyasa Sağlık İndikatörü hesaplanıyor...")
df_results = calculate_final_indicator()
print("Veri hazır, dashboard oluşturuluyor.")


# --- Grafik Fonksiyonu ---
def create_final_chart(df):
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    # Arka Plan: Nasdaq Endeksi
    fig.add_trace(go.Scatter(x=df.index, y=df['Index'], name='Nasdaq', line=dict(color='darkgrey')), secondary_y=False)
    
    # Ön Plan: Nihai İndikatör
    fig.add_trace(go.Scatter(x=df.index, y=df['MarketHealth'], name='Piyasa Sağlık Puanı', line=dict(color='#1f77b4')), secondary_y=True)
    
    # Alım/Satım Bölgeleri
    fig.add_hrect(y0=70, y1=100, fillcolor="Red", opacity=0.1, line_width=0, secondary_y=True)
    fig.add_hrect(y0=0, y1=30, fillcolor="Green", opacity=0.1, line_width=0, secondary_y=True)

    fig.update_layout(
        title_text="Piyasa Sağlık İndikatörü",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(t=50, b=10, l=10, r=10)
    )
    fig.update_yaxes(title_text="Nasdaq Fiyatı", secondary_y=False, showgrid=False)
    fig.update_yaxes(title_text="Sağlık Puanı (0-100)", secondary_y=True, range=[0, 100])
    
    return fig

# --- Grafiği Önceden Oluştur ---
final_figure = go.Figure()
latest_value = 0
if not df_results.empty:
    final_figure = create_final_chart(df_results)
    latest_value = df_results['MarketHealth'].iloc[-1]

# --- Sayfa Düzeni ---
layout = html.Div([
    dbc.Row([
        dbc.Col([
            html.H1("Piyasa Sağlık İndikatörü", className="text-center"),
            html.H4(f"Güncel Puan: {latest_value:.2f} / 100", className="text-center text-muted")
        ])
    ], className="mb-4"),

    dbc.Row([
        dbc.Col(dcc.Graph(figure=final_figure), width=12)
    ])
])