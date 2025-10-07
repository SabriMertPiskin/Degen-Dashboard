# pages/yield_curve_page.py

from dash import html, dcc
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import dash_bootstrap_components as dbc
from indicators.yield_curve import get_yield_curve_data

# 1. Veriyi hesapla
df = get_yield_curve_data()

# 2. Grafiği oluşturacak fonksiyon (Sadeleştirilmiş ve Düzeltilmiş)
def create_yield_curve_chart(df):
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    if df.empty:
        fig.update_layout(
            title_text="Veri çekilirken bir sorun oluştu. Lütfen terminali kontrol edin.",
            template="plotly_white"
        )
        return fig
        
    # Y ekseni aralıklarını sadece Spread için belirle
    spread_min, spread_max = df['Spread'].min(), df['Spread'].max()
    spread_range_buffer = (spread_max - spread_min) * 0.1
    spread_yaxis_range = [min(-1.5, spread_min - spread_range_buffer), max(4.5, spread_max + spread_range_buffer)]

    # Sol Eksen: IWM Fiyatı
    fig.add_trace(go.Scatter(x=df.index, y=df['IWM'], name='IWM (Russell 2000)', line=dict(color='darkgrey', width=1.5)), secondary_y=False)
    # Sağ Eksen: Faiz Farkı (Spread)
    fig.add_trace(go.Scatter(x=df.index, y=df['Spread'], name='10Y-2Y Spread', line=dict(color='royalblue', width=2)), secondary_y=True)

    # Yatay Eşik Çizgileri
    fig.add_hline(y=0.5, line_width=2, line_dash="dash", line_color="green", secondary_y=True, annotation_text="Spekülasyon Eşiği (+0.5%)", annotation_position="bottom right")
    fig.add_hline(y=0, line_width=1, line_dash="dash", line_color="black", secondary_y=True)

    # --- Arka Plan Renklendirmesi Kaldırıldı ---
    # Yeşil ve kırmızı dikey blokları çizen kod bölümleri silindi.

    # Grafik Ayarları
    fig.update_layout(
        title_text="Russell 2000 (IWM) ve Faiz Eğrisi - Spekülatif Rejimler",
        template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(t=80, b=20, l=20, r=20)
    )
    
    # --- IWM EKSENİ DÜZELTMESİ ---
    # Manuel 'range' parametresini kaldırarak Plotly'nin logaritmik ekseni
    # otomatik olarak ölçeklendirmesini sağlıyoruz.
    fig.update_yaxes(
        title_text="IWM Fiyatı (Log Ölçek)",
        type="log",
        secondary_y=False,
        showgrid=False
        # range parametresi kaldırıldı
    )
    # --- DÜZELTME SONU ---
    
    fig.update_yaxes(
        title_text="10Y-2Y Faiz Farkı (%)",
        secondary_y=True,
        showgrid=True,
        gridwidth=1,
        gridcolor='#f0f0f0',
        range=spread_yaxis_range
    )
    return fig

# --- Grafiği ve Son Değeri Önceden Oluştur ---
yield_curve_figure = go.Figure()
latest_spread_value = 0
if not df.empty:
    yield_curve_figure = create_yield_curve_chart(df)
    latest_spread_value = df['Spread'].iloc[-1]

# --- Sayfa Düzeni ---
layout = html.Div([
    dbc.Row([
        dbc.Col([
            html.H1("Faiz Eğrisi Analizi", className="text-center"),
            html.H4(f"Güncel 10Y-2Y Fark: {latest_spread_value:.2f}%", className="text-center text-muted")
        ])
    ], className="mb-4"),

    dbc.Row([
        dbc.Col(dcc.Graph(
            figure=yield_curve_figure,
            style={'height': '70vh'}
        ), width=12)
    ])
])