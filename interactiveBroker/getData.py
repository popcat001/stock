import yfinance as yf
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import datetime
import os

def get_data(ticker, start_date, end_date):
    # Download data
    data = yf.download(ticker, start=start_date, end=end_date)
    # Save data to a csv file
    data.to_csv('data/' + ticker + '.csv')
    return data


nvda = yf.Ticker("NVDA")
print(nvda.history(period="2y"))

nvda.info['trailingPE']


nvda.income_stmt
#nvda.get_earnings_dates()
df = nvda.earnings_dates # The EPS reported here is normal EPS, not diluted EPS

# Draw EPS and P/E ratio overtime
df.sort_index(inplace=True)
df_tmp = df[~df['Reported EPS'].isnull()] # Remove rows with missing EPS (future dates)
ax = sns.barplot(df_tmp['EPS Estimate'], order=df_tmp.index.date)
ax.set_xticklabels(ax.get_xticklabels(), rotation=30, ha="right")
plt.show()

# P/E ratio overtime (Price / EPS (TTM))



aapl = yf.Ticker("aapl")
aapl.earnings_dates