import yfinance as yf
import pandas as pd
import pandas_datareader.data as web
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np

# --- 1. PARAMETRELERİ TANIMLAMA ---
yield_tickers = ['DGS10', 'DGS2']
iwm_ticker = 'IWM'
start_date = '2010-01-01'
end_date = pd.to_datetime('today')
SPEKULASYON_ESIGI = 0.5
INVERSION_ESIGI = 0.0

# --- 2. VERİLERİ ÇEKME VE İŞLEME ---
print("Veriler FRED ve Yahoo Finance'ten çekiliyor...")

df_yield = web.DataReader(yield_tickers, 'fred', start_date, end_date)
df_yield.columns = ['10Y_Yield', '2Y_Yield']

df_iwm = yf.download(iwm_ticker, start=start_date, end=end_date, progress=False)['Close']

df = pd.concat([df_iwm, df_yield], axis=1)
df.dropna(inplace=True)
df['Spread'] = df['10Y_Yield'] - df['2Y_Yield']

print("Veri işleme tamamlandı.")

# --- 3. GÖRSELLEŞTİRME ---
print("Grafik oluşturuluyor...")
fig, ax1 = plt.subplots(figsize=(18, 9))

# SOL EKSEN (IWM Fiyatı - Logaritmik)
ax1.set_yscale('log')
# DEĞİŞİKLİK BURADA: Sütuna adıyla değil, konumuyla (ilk sütun) erişiyoruz.
ax1.plot(df.index, df.iloc[:, 0], color='darkgreen', linewidth=2, label='IWM Price (Log)')
ax1.set_ylabel('IWM Price (Log)', color='darkgreen', fontsize=14)
ax1.tick_params(axis='y', labelcolor='darkgreen')

# SAĞ EKSEN (Faiz Spread'i)
ax2 = ax1.twinx()
ax2.plot(df.index, df['Spread'], color='royalblue', linewidth=1.5, label='2s10s Spread (%)')
ax2.set_ylabel('2s10s Spread (%)', color='royalblue', fontsize=14)
ax2.tick_params(axis='y', labelcolor='royalblue')

# Eşik çizgilerini ekle
ax2.axhline(y=SPEKULASYON_ESIGI, color='green', linestyle='--', linewidth=1, label=f'Spekülasyon Eşiği > {SPEKULASYON_ESIGI}%')
ax2.axhline(y=INVERSION_ESIGI, color='black', linestyle='--', linewidth=1)

# --- 4. REJİM RENKLENDİRMESİ ---
for start, end in df[df['Spread'] > SPEKULASYON_ESIGI].groupby((df['Spread'] <= SPEKULASYON_ESIGI).cumsum()).apply(lambda x: (x.index[0], x.index[-1])):
    ax1.axvspan(start, end, facecolor='green', alpha=0.2)

for start, end in df[df['Spread'] < INVERSION_ESIGI].groupby((df['Spread'] >= INVERSION_ESIGI).cumsum()).apply(lambda x: (x.index[0], x.index[-1])):
    ax1.axvspan(start, end, facecolor='red', alpha=0.2)

# --- 5. GRAFİK AYARLARI ---
plt.title('Russell 2000 (IWM) ve Faiz Eğrisi – Spekülatif Dönem Renklendirmesi', fontsize=16)
ax1.set_xlabel('Tarih', fontsize=12)
ax1.grid(True, linestyle='--', alpha=0.6)

ax1.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax1.xaxis.set_major_locator(mdates.YearLocator(2))
ax1.xaxis.set_minor_locator(mdates.YearLocator())

lines, labels = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax2.legend(lines + lines2, labels + labels2, loc='upper left')

fig.tight_layout()
plt.show()