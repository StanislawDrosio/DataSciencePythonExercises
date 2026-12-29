import pandas as pd


def load_data(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


def basic_report(df: pd.DataFrame, target: str = 'churned') -> dict:
    numeric = df.select_dtypes(include='number')

    return {
        'rows': len(df),
        'columns': len(df.columns),
        'missing_values': int(df.isna().sum().sum()),
        'target_distribution': df[target].value_counts().to_dict() if target in df.columns else {},

        # Nowe statystyki
        'mean_values': numeric.mean().to_dict(),
        'median_values': numeric.median().to_dict(),
        'missing_by_column': df.isna().sum().to_dict(),
        'duplicate_rows': int(df.duplicated().sum())
    }


if __name__ == '__main__':
    # Dane lokalne z repo kursu (nie wymagają internetu). Uruchom z folderu ai_workshop:
    #   python analyze_heart_data.py
    data = load_data('../../../../data/churn.csv')
    print(basic_report(data))
