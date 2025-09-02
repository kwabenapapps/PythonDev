
from dataclasses import dataclass
from typing import List, Iterable, Dict
from datetime import datetime, timedelta
import csv
from collections import defaultdict, Counter

@dataclass(frozen=True)
class Transaction:
    txn_id: str
    terminal_id: str
    card_last4: str
    amount: float
    currency: str
    status: str  # APPROVED or DECLINED
    reason: str  # failure reason or empty
    timestamp: datetime

    @classmethod
    def from_row(cls, row: Dict[str, str]) -> 'Transaction':
        try:
            ts = datetime.fromisoformat(row['timestamp'].replace('Z','+00:00'))
        except Exception as e:
            raise ValueError(f"Bad timestamp for txn_id={row.get('txn_id')}: {row.get('timestamp')} ({e})")
        try:
            amt = float(row['amount'])
        except Exception as e:
            raise ValueError(f"Bad amount for txn_id={row.get('txn_id')}: {row.get('amount')} ({e})")
        return cls(
            txn_id=row['txn_id'],
            terminal_id=row['terminal_id'],
            card_last4=row['card_last4'],
            amount=amt,
            currency=row.get('currency','USD'),
            status=row['status'].upper(),
            reason=row.get('reason','').strip(),
            timestamp=ts
        )

def load_transactions(csv_path: str) -> List[Transaction]:
    with open(csv_path, newline='') as f:
        reader = csv.DictReader(f)
        required = {'txn_id','terminal_id','card_last4','amount','currency','status','reason','timestamp'}
        missing = required.difference(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV is missing columns: {sorted(missing)}")
        return [Transaction.from_row(row) for row in reader]

def summarize(transactions: Iterable[Transaction]):
    txns = list(transactions)
    total = sum(t.amount for t in txns if t.status == 'APPROVED')
    approved = sum(1 for t in txns if t.status == 'APPROVED')
    declined = sum(1 for t in txns if t.status == 'DECLINED')
    by_terminal = Counter(t.terminal_id for t in txns)
    return {
        'count': len(txns),
        'approved_count': approved,
        'declined_count': declined,
        'approved_volume': round(total, 2),
        'unique_terminals': len(by_terminal),
    }

def find_anomalies(transactions: Iterable[Transaction],
                   high_amount_threshold: float = 1000.0,
                   duplicate_minutes: int = 2):
    """Return dict of anomaly_type -> list[Transaction].
    - high_amount: amount >= threshold
    - rapid_duplicates: same card & amount within duplicate_minutes
    - frequent_declines: >= 3 declines for same card in 10 minutes
    """
    txns = sorted(list(transactions), key=lambda t: t.timestamp)
    anomalies = defaultdict(list)

    # High amount
    for t in txns:
        if t.amount >= high_amount_threshold:
            anomalies['high_amount'].append(t)

    # Rapid duplicates (same card & amount within N minutes)
    window = timedelta(minutes=duplicate_minutes)
    for i, t in enumerate(txns):
        for j in range(i+1, len(txns)):
            t2 = txns[j]
            if t2.timestamp - t.timestamp > window:
                break
            if t.card_last4 == t2.card_last4 and abs(t.amount - t2.amount) < 1e-9:
                anomalies['rapid_duplicates'].extend([t, t2])
                break

    # Frequent declines per card in 10-min rolling window
    ten = timedelta(minutes=10)
    by_card = defaultdict(list)
    for t in txns:
        by_card[t.card_last4].append(t)
    for card, lst in by_card.items():
        for i in range(len(lst)):
            window_txns = [x for x in lst[i:] if x.timestamp - lst[i].timestamp <= ten]
            declines = [x for x in window_txns if x.status == 'DECLINED']
            if len(declines) >= 3:
                anomalies['frequent_declines'].extend(declines)
                break

    return anomalies
