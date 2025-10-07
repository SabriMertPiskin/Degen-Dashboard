# indicators/yield_curve.py

import pandas as pd
import yfinance as yf
import pandas_datareader.data as web
from functools import lru_cache

# Veri çekme ve işleme fonksiyonu
@lru_cache(maxsize=None)
def get_yield_curve_data(start_date='2010-01-01'):
    """
    Faiz verilerini FRED'den, Russell 2000 verisini yfinance'dan çeker.
    """
    print("\n!!! CACHE'DE VERİ YOK, FAİZ EĞRİSİ VERİLERİ SIFIRDAN ÇEKİLİYOR !!!")
    
    yield_tickers = ['DGS10', 'DGS2']
    iwm_ticker = 'IWM'
    start_date = '2010-01-01'
    end_date = pd.to_datetime('today')
    SPEKULASYON_ESIGI = 0.5
    INVERSION_ESIGI = 0.0

    try:
        print("Veriler FRED ve Yahoo Finance'ten çekiliyor...")

        df_yield = web.DataReader(yield_tickers, 'fred', start_date, end_date)
        df_yield.columns = ['10Y_Yield', '2Y_Yield']

        df_iwm = yf.download(iwm_ticker, start=start_date, end=end_date, progress=False)['Close']

        df = pd.concat([df_iwm, df_yield], axis=1)
        df.dropna(inplace=True)
        df['Spread'] = df['10Y_Yield'] - df['2Y_Yield']
            
        # Gereksiz sütunları temizle
        df.dropna(inplace=True)

        print(">>> Faiz eğrisi verileri başarıyla çekildi ve hesaplandı.")
        return df

    except Exception as e:
        print(f"HATA: Faiz eğrisi verileri çekilirken bir sorun oluştu: {e}")
        return pd.DataFrame() # Hata durumunda boş DataFrame döndür
    
    