"""Raport z danych churn (data/churn.csv) - wersja rozszerzona i zrefaktoryzowana."""
import pandas as pd

DATA_PATH = '../../../../data/churn.csv'  # z folderu submissions/<login>/lab02/ai_workshop


def load_data(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


def basic_report(df: pd.DataFrame, target: str = 'churned') -> dict:
    return {
        'rows': len(df),
        'columns': len(df.columns),
        'missing_values': int(df.isna().sum().sum()),
        'target_distribution': df[target].value_counts().to_dict() if target in df.columns else {},
    }


def missing_by_column(df):
    counts = df.isna().sum()
    return {col: int(n) for col, n in counts.items() if n > 0}


def most_missing_column(df):
    missing = missing_by_column(df)
    if not missing:
        return None
    return max(missing.items(), key=lambda item: item[1])


def churn_rate_by(df, column):
    if column not in df.columns:
        return {}
    rates = df.groupby(column)["churned"].mean().round(3)
    return rates.to_dict()


def numeric_summary(df):
    cols = df.select_dtypes(include="number").drop(
        columns=["customer_id", "churned"], errors="ignore"
    )
    return {
        col: {
            "mean": round(float(cols[col].mean()), 2),
            "median": round(float(cols[col].median()), 2),
            "std": round(float(cols[col].std()), 2),
        }
        for col in cols.columns
    }


def extended_report(df: pd.DataFrame, target: str = 'churned') -> dict:
    report = basic_report(df, target)
    report['missing_by_column'] = missing_by_column(df)
    report['most_missing_column'] = most_missing_column(df)
    if target in df.columns:
        report['churn_rate'] = round(float(df[target].mean()), 3)
        report['churn_rate_by_contract'] = churn_rate_by(df, 'contract')
        report['churn_rate_by_internet'] = churn_rate_by(df, 'internet')
    report['numeric_summary'] = numeric_summary(df)
    return report


if __name__ == '__main__':
    # Dane lokalne z repo kursu (nie wymagają internetu). Uruchom z folderu ai_workshop:
    #   python analyze_heart_data.py
    data = load_data(DATA_PATH)
    for name, value in extended_report(data).items():
        print(f'{name}: {value}')
