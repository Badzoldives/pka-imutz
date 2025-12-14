import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error


def add_features(df):
    """
    Menambah fitur:
    - lag1: harga 1 bulan sebelumnya
    - lag2: harga 2 bulan sebelumnya
    - month_sin, month_cos: musiman
    """
    df = df.copy()
    df['lag1'] = df['price'].shift(1)
    df['lag2'] = df['price'].shift(2)

    df['month'] = df['Tanggal'].dt.month
    df['month_sin'] = np.sin(2 * np.pi * df['month']/12)
    df['month_cos'] = np.cos(2 * np.pi * df['month']/12)

    df = df.dropna().reset_index(drop=True)
    return df


def train_and_evaluate(df_features):
    """
    Melatih regresi linear + evaluasi MAE, RMSE dengan TimeSeriesSplit.
    """

    X = df_features[['lag1','lag2','month_sin','month_cos']]
    y = df_features['price']

    model = LinearRegression()
    tscv = TimeSeriesSplit(n_splits=5)

    maes, rmses = [], []

    for train_idx, test_idx in tscv.split(X):
        X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
        y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        maes.append(mean_absolute_error(y_test, y_pred))
        rmses.append(np.sqrt(mean_squared_error(y_test, y_pred)))

    return model, np.mean(maes), np.mean(rmses)


def predict_next_month(model, last_row):
    """
    Prediksi harga bulan berikutnya menggunakan baris fitur terakhir.
    """
    X_last = last_row[['lag1','lag2','month_sin','month_cos']].values.reshape(1,-1)
    return model.predict(X_last)[0]
