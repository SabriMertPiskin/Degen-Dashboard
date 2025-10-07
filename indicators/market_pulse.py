# indicators/market_pulse.py

import pandas as pd
import yfinance as yf
import pandas_ta as ta
import requests
from io import StringIO
from functools import lru_cache
import pickle
import os
from datetime import datetime, timedelta

# --- Veri Çekme ve Cache'leme Mekanizmaları (Değişiklik yok) ---
def get_nasdaq100_tickers():
    try:
        url = 'https://en.wikipedia.org/wiki/NASDAQ-100'
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers)
        tables = pd.read_html(StringIO(response.text))
        tickers_df = tables[4]
        print(">>> WIKIPEDIA'DAN HİSSE LİSTESİ ÇEKİLDİ.")
        return tickers_df['Ticker'].str.replace('.', '-', regex=False).tolist()
    except Exception:
        print("HATA: NASDAQ-100 listesi çekilemedi. Yedek liste kullanılıyor.")
        return ['AAPL', 'MSFT', 'AMZN', 'GOOGL', 'NVDA', 'TSLA', 'META']

def get_fundamental_data(tickers, cache_ttl_hours=24):
    cache_file = 'fundamentals_cache.pkl'
    if os.path.exists(cache_file):
        file_mod_time = datetime.fromtimestamp(os.path.getmtime(cache_file))
        if datetime.now() - file_mod_time < timedelta(hours=cache_ttl_hours):
            print(">>> Temel veriler dosyadan (cache) yüklendi.")
            with open(cache_file, 'rb') as f:
                return pickle.load(f)
    print(">>> YFINANCE'DAN TEMEL VERİLER ÇEKİLİYOR (Bu işlem yavaş olabilir)...")
    fundamentals = {}
    for ticker in tickers:
        try:
            info = yf.Ticker(ticker).info
            fundamentals[ticker] = {'marketCap': info.get('marketCap', 0)}
        except Exception:
            fundamentals[ticker] = {'marketCap': 0}
    with open(cache_file, 'wb') as f:
        pickle.dump(fundamentals, f)
    return fundamentals

# --- ANA HESAPLAMA FONKSİYONU (Sadece Seviye 3 kaldı) ---

@lru_cache(maxsize=None)
def calculate_final_indicator(display_start_date_str='2022-01-01'):
    print("\n!!! CACHE'DE VERİ YOK, NİHAİ İNDİKATÖR SIFIRDAN HESAPLANIYOR !!!")
    INDEX_TICKER = '^NDX'
    
    display_start_date = pd.to_datetime(display_start_date_str)
    fetch_start_date = display_start_date - pd.Timedelta(days=400) 

    tickers = get_nasdaq100_tickers()
    fundamentals = get_fundamental_data(tickers)
    market_caps = pd.Series({ticker: data['marketCap'] for ticker, data in fundamentals.items() if data['marketCap'] > 0})
    valid_tickers = market_caps.index.tolist()
    total_market_cap = market_caps.sum()
    
    try:
        all_data = yf.download(valid_tickers + [INDEX_TICKER], start=fetch_start_date, auto_adjust=True, progress=False)
        prices = all_data['Close'][valid_tickers]
        index_price = all_data['Close'][INDEX_TICKER]
        print(f">>> YFINANCE'DAN {fetch_start_date.date()} TARİHİNDEN İTİBAREN FİYAT VERİLERİ İNDİRİLDİ.")
    except Exception as e:
        print(f"HATA: Fiyat verisi çekilemedi: {e}")
        return pd.DataFrame()

    ema200 = prices.apply(lambda col: ta.ema(col, length=200))
    ema50 = prices.apply(lambda col: ta.ema(col, length=50))
    rsi = prices.apply(lambda col: ta.rsi(col, length=14))
    
    # SEVİYE 3: Ham Sağlık Puanı
    score_ema200 = ((prices - ema200) / ema200).clip(-0.5, 0.5) * 100 + 50
    score_ema50 = ((prices - ema50) / ema50).clip(-0.5, 0.5) * 100 + 50
    score_rsi = rsi
    health_score = (0.4 * score_ema200) + (0.3 * score_ema50) + (0.3 * score_rsi)
    pulse_L3_raw = health_score.multiply(market_caps, axis=1).sum(axis=1) / total_market_cap
    
    # Normalizasyon
    rolling_window = 252
    rolling_min = pulse_L3_raw.rolling(window=rolling_window).min()
    rolling_max = pulse_L3_raw.rolling(window=rolling_window).max()
    pulse_L3_normalized = (pulse_L3_raw - rolling_min) / (rolling_max - rolling_min) * 100
    pulse_L3_normalized = pulse_L3_normalized.clip(0, 100).fillna(50)

    # Yumuşatma
    smoothing_period = 10
    pulse_L3_final = pulse_L3_normalized.ewm(span=smoothing_period, adjust=False).mean()

    # Sonuçları Birleştirme
    results = pd.DataFrame({
        'Index': index_price,
        'MarketHealth': pulse_L3_final
    }).dropna()
    
    return results[results.index >= display_start_date]