# pages/home_page.py

from dash import html
import dash_bootstrap_components as dbc

layout = dbc.Container([
    dbc.Row([
        dbc.Col(html.H1("Quant Analiz Paneline Hoş Geldiniz", className="text-center"), width=12)
    ]),
    dbc.Row([
        dbc.Col(
            html.P(
                """
                Bu platform, kantitatif finans ve veri bilimi teknikleri kullanılarak geliştirilmiş
                piyasa analiz araçlarını içermektedir. Soldaki menüyü kullanarak farklı
                indikatörlere ve analiz sayfalarına ulaşabilirsiniz.
                """,
                className="lead"
            ),
            width=12,
        )
    ]),
    dbc.Row([
        dbc.Col(
            dbc.Card([
                dbc.CardHeader("Piyasa Nabzı"),
                dbc.CardBody([
                    html.P("NASDAQ-100 endeksindeki hisselerin yüzde kaçının belirli bir hareketli ortalamanın üzerinde olduğunu gösteren bir piyasa genişliği (market breadth) indikatörüdür."),
                    dbc.Button("İncele", color="primary", href="/market-pulse"),
                ])
            ]),
            width=6,
        ),
        dbc.Col(
            dbc.Card([
                dbc.CardHeader("Getiri Eğrisi"),
                dbc.CardBody([
                    html.P("Getiri eğrisi Russ2000 korelasyonunu gösteren indikatördür.\n"+"\n"),
                    dbc.Button("İncele", color="primary", href="/yield-curve"),
                ])
            ]),
            width=6,
        )
    ], className="mt-4"),
], fluid=True)