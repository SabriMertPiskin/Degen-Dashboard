# pages/yield_curve_page.py

from dash import html, dcc
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import dash_bootstrap_components as dbc
from indicators.yield_curve import get_yield_curve_data

# 1. Veriyi hesapla
df = get_yield_curve_data()

# 2. Grafiği oluşturacak fonksiyon
def create_yield_curve_chart(df):
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    # EĞER VERİ BOŞSA, HATA MESAJI GÖSTEREN BİR GRAFİK DÖNDÜR
    if df.empty:
        fig.update_layout(title_text="Veri çekilirken bir sorun oluştu. Lütfen terminali kontrol edin.")
        return fig

    # Sol Eksen: IWM Fiyatı (Logaritmik Ölçek)
    fig.add_trace(go.Scatter(x=df.index, y=df['IWM'], name='IWM (Russell 2000)', line=dict(color='darkgreen')), secondary_y=False)
    # Sağ Eksen: Faiz Farkı (Spread)
    fig.add_trace(go.Scatter(x=df.index, y=df['Spread'], name='10Y-2Y Spread', line=dict(color='blue')), secondary_y=True)

    # Yatay Eşik Çizgileri
    fig.add_hline(y=0.5, line_width=2, line_dash="dash", line_color="green", secondary_y=True, annotation_text="Spekülasyon Eşiği (+0.5%)", annotation_position="bottom right")
    fig.add_hline(y=0, line_width=1, line_dash="dash", line_color="black", secondary_y=True)

    # --- DÜZELTİLMİŞ Koşullu Arka Plan Renklendirmesi ---
    green_zone_start = None
    red_zone_start = None

    for date, row in df.iterrows():
        # Yeşil bölge mantığı
        if row['Spread'] > 0.5 and green_zone_start is None:
            green_zone_start = date
        elif row['Spread'] <= 0.5 and green_zone_start is not None:
            fig.add_vrect(x0=green_zone_start, x1=date, fillcolor="lightgreen", opacity=0.3, layer="below", line_width=0)
            green_zone_start = None # Bölgeyi kapat
        
        # Kırmızı bölge mantığı
        if row['Spread'] < 0 and red_zone_start is None:
            red_zone_start = date
        elif row['Spread'] >= 0 and red_zone_start is not None:
            fig.add_vrect(x0=red_zone_start, x1=date, fillcolor="lightcoral", opacity=0.3, layer="below", line_width=0)
            red_zone_start = None # Bölgeyi kapat

    # Döngü bittiğinde hala açık bir bölge varsa son tarihe kadar çizerek kapat
    if green_zone_start is not None:
        fig.add_vrect(x0=green_zone_start, x1=df.index[-1], fillcolor="lightgreen", opacity=0.3, layer="below", line_width=0)
    if red_zone_start is not None:
        fig.add_vrect(x0=red_zone_start, x1=df.index[-1], fillcolor="lightcoral", opacity=0.3, layer="below", line_width=0)
    # --- DÜZELTME SONU ---

    # Grafik Ayarları
    fig.update_layout(title_text="Russell 2000 (IWM) ve Faiz Eğrisi - Spekülatif Rejimler", legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
    fig.update_yaxes(title_text="IWM Fiyatı (Log Ölçek)", type="log", secondary_y=False)
    fig.update_yaxes(title_text="10Y-2Y Faiz Farkı (%)", secondary_y=True)
    
    return fig

# --- Sayfa Düzeni ---
layout = html.Div([
    dbc.Row([
        dbc.Col(dcc.Graph(figure=create_yield_curve_chart(df)), width=12)
    ])
])