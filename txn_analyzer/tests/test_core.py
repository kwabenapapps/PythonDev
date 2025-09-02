
import pathlib
from txn_analyzer.core import load_transactions, summarize, find_anomalies

DATA = pathlib.Path(__file__).resolve().parents[1] / 'data' / 'sample_transactions.csv'

def test_load_and_summarize():
    txns = load_transactions(str(DATA))
    s = summarize(txns)
    assert s['count'] == 8
    assert s['approved_count'] == 5
    assert s['declined_count'] == 3
    assert s['unique_terminals'] == 3

def test_anomalies():
    txns = load_transactions(str(DATA))
    anomalies = find_anomalies(txns, high_amount_threshold=1000.0, duplicate_minutes=2)
    assert 'frequent_declines' in anomalies
    assert len(anomalies['frequent_declines']) >= 3
    assert 'rapid_duplicates' in anomalies
